import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => config)

api.interceptors.response.use(
  (res) => {
    // 后端统一返回 {code, message, data}，解包返回 inner data
    return res.data?.data ?? res.data
  },
  (err) => {
    console.error('API Error:', err)
    return Promise.reject(err)
  }
)

export default api