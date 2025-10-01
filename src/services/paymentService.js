import api from './api';

export const paymentService = {
  async getPayments(page = 1, perPage = 10) {
    const response = await api.get('/payments', {
      params: { page, per_page: perPage }
    });
    return response.data;
  },

  async createPayment(paymentData) {
    const response = await api.post('/payments', paymentData);
    return response.data;
  },

  async getPayment(paymentId) {
    const response = await api.get(`/payments/${paymentId}`);
    return response.data;
  },

  async getScheduledPayments() {
    const response = await api.get('/payments/scheduled');
    return response.data;
  },

  async schedulePayment(scheduleData) {
    const response = await api.post('/payments/schedule', scheduleData);
    return response.data;
  },

  async cancelScheduledPayment(scheduledId) {
    const response = await api.delete(`/payments/scheduled/${scheduledId}`);
    return response.data;
  },

  async getBalance() {
    const response = await api.get('/payments/balance');
    return response.data;
  },
}; 