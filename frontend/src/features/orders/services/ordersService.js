import { getCurrentTable } from '../../customer/services/tableService.js'

const STORAGE_KEY = 'gaia-roots-demo-orders-v1'
let memoryOrders = []

function readOrders() {
  try {
    const stored = window.localStorage.getItem(STORAGE_KEY)
    if (stored) {
      const parsed = JSON.parse(stored)
      return Array.isArray(parsed) ? parsed : []
    }
  } catch {
    // Fall back to the in-memory order list.
  }

  return memoryOrders
}

function writeOrders(orders) {
  memoryOrders = orders

  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(orders))
  } catch {
    // The order remains available for the current page session.
  }
}

function createOrderId() {
  const randomPart = Math.random().toString(36).slice(2, 7).toUpperCase()
  return `DEMO-${Date.now()}-${randomPart}`
}

export async function createDemoOrder(cartItems, customerNote = '') {
  const table = getCurrentTable()

  if (!table) {
    const error = new Error('ابتدا میز نمایشی را انتخاب کن.')
    error.status = 401
    throw error
  }

  if (!Array.isArray(cartItems) || cartItems.length === 0) {
    throw new Error('سبد خرید خالی است.')
  }

  const orderId = createOrderId()
  const items = cartItems.map((item, index) => {
    const quantity = Number(item.quantity)
    const unitPrice = Number(item.unitPrice)
    const addons = (item.addons || []).map((addon) => ({
      addon_name_snapshot: addon.name,
      quantity: Number(addon.quantity),
      line_total: Number(addon.unitPrice) * Number(addon.quantity) * quantity,
    }))

    return {
      id: `${orderId}-${index + 1}`,
      food_name_snapshot: item.name,
      quantity,
      status: 'QUEUED',
      line_total: unitPrice * quantity,
      addons,
    }
  })

  const total = items.reduce(
    (sum, item) => sum + item.line_total + item.addons.reduce((addonSum, addon) => addonSum + addon.line_total, 0),
    0,
  )

  const order = {
    id: orderId,
    table_number: table.table_number,
    status: 'QUEUED',
    payment_status: 'DEMO_ONLY',
    total,
    items,
    customer_note: String(customerNote).trim(),
    created_at: new Date().toISOString(),
    is_demo: true,
  }

  writeOrders([order, ...readOrders()])
  return order
}

export async function getMyOrders() {
  return [...readOrders()].sort((first, second) =>
    String(second.created_at).localeCompare(String(first.created_at)),
  )
}

export async function getOrder(orderId) {
  const order = readOrders().find((entry) => entry.id === orderId)
  if (!order) throw new Error('سفارش نمایشی پیدا نشد.')
  return order
}

// Staff operations are intentionally unavailable in the static prototype.
export async function getKitchenOrders() { return [] }
export async function getServiceReadyOrders() { return [] }
export async function deliverServiceOrder() { throw new Error('پنل کارکنان در Prototype فعال نیست.') }
export async function updateKitchenItemStatus() { throw new Error('پنل کارکنان در Prototype فعال نیست.') }
