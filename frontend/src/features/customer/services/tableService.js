import { loadMockData } from '../../../shared/services/mockDataService.js'

const SESSION_STORAGE_KEY = 'gaia-roots-demo-table-session'
const TABLE_STORAGE_KEY = 'gaia-roots-demo-current-table'

let memorySessionToken = null
let memoryTable = null

export class TableApiError extends Error {
  constructor(message, status = 0) {
    super(message)
    this.name = 'TableApiError'
    this.status = status
  }
}

export function normalizeDigits(value) {
  return String(value)
    .replace(/[۰-۹]/g, (digit) => String(digit.charCodeAt(0) - 1776))
    .replace(/[٠-٩]/g, (digit) => String(digit.charCodeAt(0) - 1632))
}

function readStoredTable() {
  try {
    const stored = window.sessionStorage.getItem(TABLE_STORAGE_KEY)
    return stored ? JSON.parse(stored) : memoryTable
  } catch {
    return memoryTable
  }
}

function saveSession(table) {
  const token = `demo-session-${table.id}`
  memorySessionToken = token
  memoryTable = table

  try {
    window.sessionStorage.setItem(SESSION_STORAGE_KEY, token)
    window.sessionStorage.setItem(TABLE_STORAGE_KEY, JSON.stringify(table))
  } catch {
    // Keep the demo table selection in memory when storage is unavailable.
  }

  return {
    table_session_token: token,
    table_number: table.table_number,
    table_id: table.id,
  }
}

async function findTable(predicate) {
  const data = await loadMockData('tables.json')
  return (data.tables || []).find((table) => table.is_active && predicate(table))
}

export function getTableSessionToken() {
  try {
    return window.sessionStorage.getItem(SESSION_STORAGE_KEY) || memorySessionToken
  } catch {
    return memorySessionToken
  }
}

export function getCurrentTable() {
  return readStoredTable()
}

export function clearTableSession() {
  memorySessionToken = null
  memoryTable = null

  try {
    window.sessionStorage.removeItem(SESSION_STORAGE_KEY)
    window.sessionStorage.removeItem(TABLE_STORAGE_KEY)
  } catch {
    // The in-memory table selection is still cleared.
  }
}

export async function verifyManualTable(tableNumber, accessCode) {
  const normalizedNumber = normalizeDigits(tableNumber).trim()
  const normalizedCode = normalizeDigits(accessCode).trim()

  const table = await findTable((entry) =>
    String(entry.table_number) === normalizedNumber &&
    entry.access_code === normalizedCode,
  )

  if (!table) {
    throw new TableApiError('شماره میز یا کد آزمایشی نادرست است.', 404)
  }

  return saveSession(table)
}

export async function resolveQrTable(token) {
  const table = await findTable((entry) => entry.qr_token === token)

  if (!table) {
    throw new TableApiError('کد QR نمایشی معتبر نیست.', 404)
  }

  return saveSession(table)
}

export async function getCurrentTableSession() {
  const table = getCurrentTable()
  if (!table) throw new TableApiError('ابتدا میز را انتخاب کن.', 401)
  return table
}

export async function endCurrentTableSession() {
  clearTableSession()
}
