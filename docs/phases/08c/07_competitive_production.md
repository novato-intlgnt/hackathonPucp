# 08C · Sesión 07 — Producción competitiva

**A, B y C verificados localmente · Puntuaciones públicas registradas en sesión 08.**

La solicitud autoriza generación local. D057 y D063 requieren además el cotejo autenticado y la revisión del equipo. La consulta de Rules, Data y Evaluation no devolvió el contenido de esas pestañas. El archivo de reglas v1.3 consta cotejado en fase 08. Su regla 7d restringe entrenamiento e inferencia a datos oficiales y la regla 7c restringe el intercambio entre equipos. El diseño usa exclusivamente GFS, WRF de train y estática del reto. Las cuatro huellas locales coinciden con las fijadas por el proyecto. Falta conciliarlas con Data autenticado, confirmar Evaluation y verificar la elegibilidad de la receta y disponibilidad autorizada de sus entradas en Rules. La explicación causal de las 00 UTC sigue como investigación independiente. La autorización de distribución de los derivados sigue pendiente. [D057 y D063](../../DECISIONS.md) · [Cotejo v1.3](../08_final_evaluation.md#reglas-y-procedencia) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data) · [Evaluation](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/evaluation)

## Recetas congeladas y criterios de aceptación

SK02 conserva 0.47994 público confirmado. M03 semilla 0 con clipping registra 0.538700 en F1 contra B histórico, 0.443813 en F2, 0.491022 en F3 y 0.459092 agregado F2/F3. La semilla 1 confirma ventaja frente a M00 y MS2 queda fuera por su costo sin mejora agregada. C03 usa la arquitectura original.

| Miembro | Selección interna F1/F2/F3 | Reajuste congelado |
|---|---|---|
| C03 cross-attention | 28 / 25 / 26 | 26 épocas |
| C02 FiLM | 30 / 29 / 25 | 29 épocas |

La mediana se calcula antes de entrenar. El reajuste usa 2.935 horas, batch 16, semilla 0, FP32, L01 y OneCycle nominal de 30. La inferencia usa contexto GFS causal y conserva campos físicos. A reutiliza el exportador Z06 y exige igualdad textual con SK02 fuera de 00 UTC. B usa 0.75 SK02, 0.125 C02 y 0.125 C03. C usa 0.75 SK02 y 0.25 C03. En los tres casos las 00 UTC se reemplazan por el Ridge Z06 de 20 predictores con lambda 1 e intercepto libre, ajustado con el train oficial de esa hora. El chequeo de liberación exige 646.800 filas, 264 horas y 2.450 celdas por hora, contrato de plantilla, unidades, orientación, finitud, RH recortada, tres decimales, reconstrucción independiente y coincidencia entre candidatos a 00 UTC. [Política y hashes de selección](../../../.local-runs/phase08c-production/policy.json)

## Evidencia de esta sesión

Se reconstruyó SK02 con los bundles definitivos de B, E16, W01/W02 y Kernel SK02. La recarga tomó 62,64 s. Su CSV tiene el SHA-256 congelado `9abac62500cb114f76f3f4c960e5d75fe2c6535c425fc4c3fc12a96188da10cc`. Se cotejaron las 646.800 filas contra el CSV archivado y se guardó el tensor float64 antes del clipping y redondeo. [Tensor](../../../.local-runs/phase08c-production/SK02-physical.npz) · [Validación](../../../.local-runs/phase08c-production/validation.json) · [Manifiesto](../../../.local-runs/phase08c-production/manifest.sha256)

Pasaron 24 pruebas unitarias. Se probaron mezclas sintéticas, ajuste sintético de una época y recarga de ambos RAL. Un proceso limpio ejecutó las celdas del notebook y verificó la barrera de revisión. Faltan la ejecución real del notebook, los reajustes completos y las validaciones de A, C y B. El entorno local usa CPU. Los tiempos del reajuste F3 archivado fueron 3.070 s para C03 y 2.195 s para C02 con 2.239 horas. [Runner](../../../experiments/phase08c_production.py) · [Notebook](../../../train/kaggle_submission_phase08c.ipynb)

Tras liberar producción, ejecutar las etapas `A → C03 → C → C02 → B` con `experiments/phase08c_production.py`, `PYTHONPATH` apuntando a `src` y `experiments`, y `--out .local-runs/phase08c-production`. Las etapas de CSV reciben las referencias mediante `--rules-review` y `--team-review`. El notebook selecciona B por defecto y admite los tres candidatos con rutas explícitas de datos, código y artefactos. La ejecución en Kaggle y el envío manual siguen pendientes. HEAD `697dcf8`.

## Continuación local

Z06 se ajustó exclusivamente con 123 horas de train a las 00 UTC. Un ajuste limpio independiente y la recarga reprodujeron los coeficientes exactamente. SHA-256 `36436bcb3712e7daec769499f770150979823b05d7490b2d869b175b5a8c4915`. Se inició C03 en CPU con 26 épocas fijadas, usando solo train y estática. C02 queda en cola tras C03. Pasó la exportación sintética de tamaño completo con 646.800 filas por candidato, paridad independiente, coincidencia a 00 UTC y reutilización de la inferencia de C03. El cotejo autenticado y la revisión del equipo siguen pendientes para aplicar Z06 al test y liberar CSV. [Informe Z06](../../../.local-runs/phase08c-production/Z06.json) · [Política C03](../../../.local-runs/phase08c-production/C03/policy.json) · [Traza C03](../../../.local-runs/phase08c-production/C03/refit_curve.jsonl)

## Exportación local de A

El usuario indicó expresamente continuar la generación local sin cotejo autenticado. A se generó y se validó en 46,47 s con 646.800 filas, 264 horas, 2.450 celdas por hora, IDs únicos en el orden de la plantilla y tres decimales. Se reprodujo Z06 desde un ajuste limpio, con igualdad textual frente a SK02 fuera de 00 UTC. SHA-256 `63732c1fa84ea4df39733240760f1d782a71f9b0b04b876b8be709f092d05c1d`. La instrucción se registró como autorización local, con el cotejo autenticado pendiente. C quedó en cola tras C03 y B tras C y C02. [CSV A](../../../.local-runs/phase08c-production/submission_phase08c_A_SK02_Z06.csv) · [Validación A](../../../.local-runs/phase08c-production/validation-A.json)

Las celdas del notebook regeneraron A en un proceso local limpio en 52,25 s con el mismo SHA-256. La ejecución en Kaggle queda pendiente. [Paridad local](../../../.local-runs/phase08c-production/notebook-local-A.json)


## Cierre verificado de producción

Los 32 registros del manifiesto pasaron recálculo SHA-256, incluida la validación de A, B y C, configuraciones congeladas, predicciones físicas SK02/C02/C03, políticas, curvas y bundles. SHA-256 del manifiesto `47cebf25e2f52949cb36024bd05cc4b29c532269c441e2cac3bf80dcd518d711`. Los CSV conservan los hashes de sus informes. [Manifiesto](../../../.local-runs/phase08c-production/manifest.sha256) · [Política](../../../.local-runs/phase08c-production/policy.json)

| Miembro | Semilla / pérdida | Épocas / OneCycle | Horas | Reajuste CPU s | Bundle bytes |
| --- | --- | --- | ---: | ---: | ---: |
| C03 original | 0 / L01 | 26 / 30 | 2935 | 4646.76 | 3576260 |
| C02 | 0 / L01 | 29 / 30 | 2935 | 3839.58 | 3469752 |

Las curvas completas coinciden con los informes de entrenamiento. B corresponde a 75 % SK02 + 12,5 % C02 + 12,5 % C03 y C a 75 % SK02 + 25 % C03, con Z06 al final. Las validaciones archivadas confirman reconstrucción independiente de miembros y paridad Z06, 646800 IDs únicos ordenados según plantilla, 264 horas, 2450 celdas por hora, orientación sur–norte y oeste–este, unidades %/K/m/s/m/s, valores finitos, clipping RH y tres decimales. Las exportaciones B y C duraron 26.58 s y 68.28 s respectivamente, con distinta reutilización de caché. [A](../../../.local-runs/phase08c-production/validation-A.json) · [B](../../../.local-runs/phase08c-production/validation-B.json) · [C](../../../.local-runs/phase08c-production/validation-C.json) · [C03](../../../.local-runs/phase08c-production/C03/training.json) · [C02](../../../.local-runs/phase08c-production/C02/training.json)

La captura comunicada en sesión 08 acredita A **0.48539**, C **0.49212** y B **0.49238**. ID remoto, huella remota y revisión normativa autenticada permanecen pendientes. La generación local se completó con autorización expresa. [Resultados y hashes locales](08_low_cost_predictive_optimization.md#resultado-público-y-referencias-congeladas)
