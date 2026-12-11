import { mockMenuResponse } from '../mocks/menuMockResponse.js'

import {
  normalizeMenuItem,
  normalizeMenuResponse,
} from '../utils/normalizeMenuResponse.js'

export async function getPublicMenu() {
  // Replace this source with the public catalog API later.
  return normalizeMenuResponse(mockMenuResponse)
}

export async function getMenuItemById(itemId) {
  // Replace this source with the item detail API later.
  const item = mockMenuResponse.items.find(
    (entry) => String(entry.id) === String(itemId),
  )

  return item ? normalizeMenuItem(item) : null
}