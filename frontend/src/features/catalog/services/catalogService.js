import {
  normalizeMenuResponse,
} from '../utils/normalizeMenuResponse.js'
import {
  loadMockData,
  resolvePublicAsset,
} from '../../../shared/services/mockDataService.js'

async function getNormalizedMenu() {
  const [response, categoryResponse] = await Promise.all([
    loadMockData('menu.json'),
    loadMockData('categories.json'),
  ])
  const normalizedResponse = {
    categories: categoryResponse.categories || [],
    items: (response.items || []).map((item) => ({
      ...item,
      image_url: resolvePublicAsset(item.image_url),
    })),
  }

  return normalizeMenuResponse(normalizedResponse)
}

export async function getPublicMenu() {
  return getNormalizedMenu()
}

export async function getMenuItemById(itemId) {
  const menu = await getNormalizedMenu()
  const item = menu.items.find((entry) => entry.id === String(itemId))

  return item || null
}
