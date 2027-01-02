import axios from 'axios'

const api = axios.create({
    baseURL: process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000',
})

export const getImageUrl = (image) => {
    if (!image) return ''

    const imageUrl = new URL(image, window.location.origin)
    if (imageUrl.pathname.startsWith('/images/')) {
        return `${window.location.origin}${imageUrl.pathname}`
    }

    return imageUrl.href
}

export default api
