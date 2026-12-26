import axios from 'axios';
const API=axios.create({
    baseURL: 'http://localhost:8000',
    headers: {
        'Content-Type':'application/json',
    },
});

export const calculateOption=async(inputs)=>{
    const response=await API.post('/calculate',inputs);
    return response.data;
};

export const calculateGreeks=async(inputs)=>{
    const response=await API.post('/greeks',inputs);
    return response.data;
};
