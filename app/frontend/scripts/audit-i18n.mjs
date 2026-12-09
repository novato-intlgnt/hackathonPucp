import path from 'node:path'
import { fileURLToPath } from 'node:url'
import ts from 'typescript'

const root = fileURLToPath(new URL('../', import.meta.url))
const configPath = path.join(root, 'tsconfig.json')
const config = ts.readConfigFile(configPath, ts.sys.readFile)
const { fileNames, options } = ts.parseJsonConfigFileContent(config.config, ts.sys, root)
const program = ts.createProgram(fileNames, options)
const checker = program.getTypeChecker()
const catalog = program.getSourceFile(path.join(root, 'src/i18n/es-PE.ts'))
const entries = new Map()
const errors = []
const groups = new Map()
const used = new Set()
const attributes = new Set(['aria-label', 'aria-description', 'aria-valuetext', 'alt', 'title', 'placeholder', 'label', 'detail'])
const exempt = new Set(['Pastoreo', 'Andino', 'Pastoreo Andino', 'Cordillera Blanca', 'Lima', '°C', 'K', 'km', 'm', 'm/s', 'hPa', 'UTC', 'Lat.', 'Lon.'])

function walk(node, visit) {
  visit(node)
  ts.forEachChild(node, child => walk(child, visit))
}

walk(catalog, node => {
  if (!ts.isPropertyAssignment(node) || !ts.isStringLiteral(node.name)) return
  const key = node.name.text
  if (entries.has(key)) errors.push(`Clave duplicada: ${key}`)
  if (!ts.isStringLiteral(node.initializer) || !node.initializer.text.trim()) {
    errors.push(`Recurso vacío o inválido: ${key}`)
    return
  }
  const message = node.initializer.text
  if (/[{}]/.test(message.replace(/\{\w+\}/g, ''))) errors.push(`Interpolación inválida: ${key}`)
  entries.set(key, message)
})

for (const source of program.getSourceFiles()) {
  const relative = path.relative(root, source.fileName).split(path.sep).join('/')
  if (!relative.startsWith('src/') || /\.(test|spec)\./.test(relative) || source.isDeclarationFile) continue
  const module = relative.split('/')[relative.startsWith('src/features/') ? 2 : 1]
  const group = groups.get(module) ?? { keys: new Set(), candidates: [] }
  groups.set(module, group)

  function candidate(node, value) {
    const label = value.trim().replace(/^[·\s]+|[·\s]+$/g, '')
    if (!/\p{L}/u.test(label) || exempt.has(label)) return
    if (relative === 'src/features/terrain/TerrainMap.tsx'
      && (label.startsWith('Produced using Copernicus WorldDEM-30') || label.startsWith('Las organizaciones a cargo del programa Copernicus'))) return
    const { line } = source.getLineAndCharacterOfPosition(node.getStart(source))
    group.candidates.push({ file: relative, line: line + 1, text: label })
  }

  function expression(node) {
    if (!node) return
    if (ts.isStringLiteralLike(node)) candidate(node, node.text)
    if (ts.isTemplateExpression(node)) candidate(node, node.getText(source))
    if (ts.isConditionalExpression(node)) {
      expression(node.whenTrue)
      expression(node.whenFalse)
    }
    if (ts.isBinaryExpression(node) && [ts.SyntaxKind.AmpersandAmpersandToken, ts.SyntaxKind.QuestionQuestionToken, ts.SyntaxKind.BarBarToken].includes(node.operatorToken.kind)) expression(node.right)
  }

  walk(source, node => {
    if (ts.isJsxText(node)) candidate(node, node.getFullText(source))
    if (ts.isJsxAttribute(node) && attributes.has(node.name.getText(source))) {
      expression(node.initializer && ts.isJsxExpression(node.initializer) ? node.initializer.expression : node.initializer)
    }
    if (ts.isJsxExpression(node) && !ts.isJsxAttribute(node.parent)) expression(node.expression)
    if (!ts.isCallExpression(node) || !node.arguments.length || !['t', 'message'].includes(node.expression.getText(source))) return
    const argument = checker.getTypeAtLocation(node.arguments[0])
    for (const type of argument.isUnion() ? argument.types : [argument]) {
      if (!type.isStringLiteral()) continue
      if (!entries.has(type.value)) errors.push(`Clave inexistente: ${type.value} en ${relative}`)
      else {
        used.add(type.value)
        group.keys.add(type.value)
      }
    }
  })
}

for (const key of entries.keys()) {
  if (!used.has(key)) errors.push(`Clave sin uso: ${key}`)
}

const pluralParameters = key => new Set(entries.get(key)?.match(/\{\w+\}/g))
for (const key of entries.keys()) {
  if (!key.endsWith('One')) continue
  const other = key.replace(/One$/, 'Other')
  const oneParams = pluralParameters(key)
  const otherParams = pluralParameters(other)
  if (!entries.has(other) || oneParams.size !== otherParams.size || [...oneParams].some(param => !otherParams.has(param))) {
    errors.push(`Variantes plurales incompatibles: ${key}, ${other}`)
  }
}

const modules = Object.fromEntries([...groups].sort(([a], [b]) => a.localeCompare(b)).map(([name, group]) => [
  name, { spanishKeys: group.keys.size, quechuaKeys: 0, candidates: group.candidates },
]))
if (process.argv.includes('--json')) console.log(JSON.stringify({ modules, errors }, null, 2))
else {
  console.table(Object.fromEntries(Object.entries(modules).map(([name, group]) => [
    name, { 'claves es-PE': group.spanishKeys, 'claves quz-PE': group.quechuaKeys, candidatos: group.candidates.length },
  ])))
  for (const error of errors) console.error(error)
}
process.exitCode = errors.length ? 1 : 0
