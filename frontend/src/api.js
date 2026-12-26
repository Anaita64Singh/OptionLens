
import axios from 'axios';

const API = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const calculateOption = async (inputs) => {
  const response = await API.post('/calculate', inputs);
  return response.data;
};

export const calculateAmericanOption = async (inputs) => {
  const response = await API.post('/calculate-american', inputs);
  return response.data;
};

export const calculateGreeks = async (inputs) => {
  const response = await API.post('/greeks', inputs);
  return response.data;
};

export const getMarkets = async () => {
  const response = await API.get('/markets');
  return response.data;
};

export const getMarketInstruments = async (marketCode) => {
  const response = await API.get(`/markets/${marketCode}/instruments`);
  return response.data;
};

export const calculateAmericanGreeks = async (inputs) => {
  const response = await API.post('/greeks-american', inputs);
  return response.data;
};

export const generateQuantInsights = async (inputs) => {
  const response = await API.post('/quant-insights', inputs);
  return response.data;
};
