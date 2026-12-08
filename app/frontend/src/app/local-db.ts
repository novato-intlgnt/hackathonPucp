import { mocksEnabled } from '../api/http'

export class LocalDatabaseBlocked extends Error {}

export function localTransaction<T>(name: 'drafts' | 'outbox', mode: IDBTransactionMode, operation: (store: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    const opening = indexedDB.open(`pastoreo-${mocksEnabled ? 'demo' : 'real'}`, 2)
    opening.onupgradeneeded = ({ oldVersion }) => {
      if (oldVersion < 1) opening.result.createObjectStore('drafts', { keyPath: 'slot' })
      opening.result.createObjectStore('outbox', { keyPath: 'id' })
    }
    opening.onerror = () => reject(opening.error)
    opening.onblocked = () => {
      reject(new LocalDatabaseBlocked('Cierra las otras pestañas de Pastoreo Andino e inténtalo de nuevo.'))
      opening.onsuccess = () => opening.result.close()
    }
    opening.onsuccess = () => {
      const database = opening.result
      database.onversionchange = () => database.close()
      try {
        const transaction = database.transaction(name, mode)
        const request = operation(transaction.objectStore(name))
        transaction.oncomplete = () => resolve(request.result)
        transaction.onabort = () => reject(
          (request.readyState === 'done' && request.error) || transaction.error || new Error('Se interrumpió el almacenamiento local.'),
        )
      } catch (error) {
        reject(error)
      } finally {
        database.close()
      }
    }
  })
}
