export async function responseJson(response) {
  if (!response.ok) {
    throw new Error('The request could not be completed. Please try again.')
  }
  return response.json()
}
