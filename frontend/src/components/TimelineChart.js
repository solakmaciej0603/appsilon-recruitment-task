// src/components/TimelineChart.js
import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const TimelineChart = ({ data }) => {
  // Process data to count observations per year
  const getChartData = () => {
    if (!data || data.length === 0) return [];
    
    const countsByYear = data.reduce((acc, item) => {
      const year = new Date(item.date).getFullYear();
      if (!isNaN(year)) {
        acc[year] = (acc[year] || 0) + 1;
      }
      return acc;
    }, {});
    
    return Object.keys(countsByYear).map(year => ({
      year: parseInt(year),
      count: countsByYear[year],
    })).sort((a, b) => a.year - b.year);
  };
  
  const chartData = getChartData();

  return (
    <div style={{ height: '300px', width: '100%' }}>
      <h3>Observation Timeline</h3>
      {chartData.length > 0 ? (
        <ResponsiveContainer>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="year" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="count" stroke="#8884d8" name="Observations" />
          </LineChart>
        </ResponsiveContainer>
      ) : (
        <p>No timeline data available for this selection.</p>
      )}
    </div>
  );
};

export default TimelineChart;