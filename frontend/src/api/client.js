import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const auth = {
  register: (email, username, password) =>
    client.post('/auth/register', { email, username, password }),
  login: (email, password) =>
    client.post('/auth/login', { email, password }),
}

export const steganography = {
  encode: (carrier, secret, algorithm = 'lsb') => {
    const formData = new FormData()
    formData.append('file', carrier)
    formData.append('secret_data', secret)
    formData.append('algorithm', algorithm)
    return client.post('/api/encode', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  decode: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return client.post('/api/decode', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  getJob: (jobId) => client.get(`/api/jobs/${jobId}`),
  downloadResult: (jobId) => client.get(`/api/results/${jobId}`, { responseType: 'blob' }),
  getCapacity: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return client.post('/api/capacity', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

export default client
