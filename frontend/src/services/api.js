import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('smart_kitchen_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err?.response?.status === 401) {
      localStorage.removeItem('smart_kitchen_token');
    }
    return Promise.reject(err);
  }
);

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
};

export const ingredientAPI = {
  getCatalog: (params) => api.get('/ingredients/catalog', { params }),
  updatePrice: (id, estimated_price_inr) =>
    api.put(`/ingredients/catalog/${id}/price`, { estimated_price_inr }),
  getInventory: (params) => api.get('/ingredients', { params }),
  addInventory: (data) => api.post('/ingredients', data),
  updateInventory: (id, data) => api.put(`/ingredients/${id}`, data),
  deleteInventory: (id) => api.delete(`/ingredients/${id}`),
  getExpiring: (days_threshold = 3) =>
    api.get('/ingredients/expiring', { params: { days_threshold } }),
};

export const recipeAPI = {
  list: (params) => api.get('/recipes', { params }),
  getDetails: (id) => api.get(`/recipes/${id}`),
  recommend: (data) => api.post('/recipes/recommend', data),
  calculateQuantities: (data) => api.post('/recipes/calculate-quantities', data),
};

export const aiAPI = {
  detectIngredients: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/ai/detect-ingredients', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  chatAssistant: (message, ingredients = []) =>
    api.post('/assistant/chat', { message, ingredients }),
};

export const favouriteAPI = {
  list: () => api.get('/favourites'),
  add: (recipe_id) => api.post('/favourites', { recipe_id }),
  remove: (id) => api.delete(`/favourites/${id}`),
};

export const shoppingAPI = {
  get: () => api.get('/shopping-list'),
  add: (data) => api.post('/shopping-list', data),
  update: (id, data) => api.put(`/shopping-list/${id}`, data),
  remove: (id) => api.delete(`/shopping-list/${id}`),
};

export const mealPlanAPI = {
  list: () => api.get('/meal-plans'),
  upsert: (data) => api.post('/meal-plans', data),
  update: (id, data) => api.put(`/meal-plans/${id}`, data),
  remove: (id) => api.delete(`/meal-plans/${id}`),
  generateShoppingList: () => api.post('/meal-plans/shopping-list'),
};

export const preferenceAPI = {
  get: () => api.get('/preferences'),
  update: (data) => api.put('/preferences', data),
};

export default api;
