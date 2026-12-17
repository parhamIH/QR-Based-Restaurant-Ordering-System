import {
  loadMockData,
  resolvePublicAsset,
} from '../../../shared/services/mockDataService.js'

export async function getPublicRestaurantInfo() {
  const restaurant = await loadMockData('restaurant.json')

  return {
    ...restaurant,
    logo: resolvePublicAsset(restaurant.logo),
    hero_image: resolvePublicAsset(restaurant.hero_image),
    about_image: resolvePublicAsset(restaurant.about_image),
  }
}
