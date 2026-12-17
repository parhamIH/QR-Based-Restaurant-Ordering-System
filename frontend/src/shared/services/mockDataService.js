export async function loadMockData(fileName) {
  const response = await fetch(
    `${import.meta.env.BASE_URL}mock-data/${fileName}`,
    { headers: { Accept: 'application/json' } },
  )

  if (!response.ok) {
    throw new Error(`دریافت داده نمایشی ناموفق بود (${response.status}).`)
  }

  return response.json()
}

export function resolvePublicAsset(path) {
  if (!path) return null

  if (/^(https?:|data:|blob:)/i.test(path)) {
    return path
  }

  return `${import.meta.env.BASE_URL}${String(path).replace(/^\/+/, '')}`
}
