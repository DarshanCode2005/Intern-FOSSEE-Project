import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Bar, Line, Pie } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

function Charts({ data }) {
  if (!data || !data.data || data.data.length === 0) {
    return null;
  }

  const equipmentData = data.data;
  const equipmentNames = equipmentData.map(item => item['Equipment Name']);
  const flowrates = equipmentData.map(item => item.Flowrate);
  const pressures = equipmentData.map(item => item.Pressure);
  const temperatures = equipmentData.map(item => item.Temperature);

  // Type distribution data
  const typeDistribution = data.summary.type_distribution || {};
  const typeLabels = Object.keys(typeDistribution);
  const typeCounts = Object.values(typeDistribution);

  // Bar chart data for Flowrate with unified color scheme
  const flowrateChartData = {
    labels: equipmentNames,
    datasets: [
      {
        label: 'Flowrate (L/min)',
        data: flowrates,
        backgroundColor: flowrates.map(() => 'rgba(99, 102, 241, 0.7)'),
        borderColor: 'rgba(99, 102, 241, 1)',
        borderWidth: 2,
        borderRadius: 8,
        borderSkipped: false,
      },
    ],
  };

  // Line chart data for Pressure and Temperature
  const pressureTempChartData = {
    labels: equipmentNames,
    datasets: [
      {
        label: 'Pressure (bar)',
        data: pressures,
        borderColor: 'rgba(229, 62, 62, 1)',
        backgroundColor: 'rgba(229, 62, 62, 0.1)',
        borderWidth: 3,
        fill: true,
        tension: 0.4,
        pointRadius: 5,
        pointHoverRadius: 7,
        pointBackgroundColor: 'rgba(229, 62, 62, 1)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        yAxisID: 'y',
      },
      {
        label: 'Temperature (°C)',
        data: temperatures,
        borderColor: 'rgba(49, 130, 206, 1)',
        backgroundColor: 'rgba(49, 130, 206, 0.1)',
        borderWidth: 3,
        fill: true,
        tension: 0.4,
        pointRadius: 5,
        pointHoverRadius: 7,
        pointBackgroundColor: 'rgba(49, 130, 206, 1)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        yAxisID: 'y1',
      },
    ],
  };

  // Pie chart data for type distribution with unified color palette
  const modernColors = [
    'rgba(99, 102, 241, 0.85)',   // Indigo
    'rgba(139, 92, 246, 0.85)',   // Purple
    'rgba(168, 85, 247, 0.85)',   // Violet
    'rgba(147, 51, 234, 0.85)',   // Purple-600
    'rgba(124, 58, 237, 0.85)',   // Purple-700
    'rgba(109, 40, 217, 0.85)',   // Purple-800
    'rgba(79, 70, 229, 0.85)',    // Indigo-700
    'rgba(67, 56, 202, 0.85)',    // Indigo-800
  ];

  const pieChartData = {
    labels: typeLabels,
    datasets: [
      {
        label: 'Equipment Types',
        data: typeCounts,
        backgroundColor: modernColors.slice(0, typeLabels.length),
        borderColor: modernColors.slice(0, typeLabels.length).map(color => 
          color.replace('0.8', '1')
        ),
        borderWidth: 2,
        hoverOffset: 8,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    layout: {
      padding: {
        top: 10,
        bottom: 10,
        left: 10,
        right: 10,
      },
    },
    plugins: {
      legend: {
        position: 'top',
        align: 'center',
        labels: {
          font: {
            size: 13,
            weight: '500',
            family: "'Inter', sans-serif",
          },
          padding: 18,
          usePointStyle: true,
          pointStyle: 'circle',
          boxWidth: 12,
          boxHeight: 12,
          color: '#2d3748',
        },
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.85)',
        padding: 14,
        titleFont: {
          size: 14,
          weight: '600',
          family: "'Inter', sans-serif",
        },
        bodyFont: {
          size: 13,
          family: "'Inter', sans-serif",
        },
        cornerRadius: 10,
        displayColors: true,
        borderColor: 'rgba(255, 255, 255, 0.1)',
        borderWidth: 1,
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        grid: {
          color: 'rgba(0, 0, 0, 0.06)',
          drawBorder: false,
        },
        ticks: {
          font: {
            size: 12,
            family: "'Inter', sans-serif",
          },
          color: '#4a5568',
        },
      },
      x: {
        grid: {
          display: false,
          drawBorder: false,
        },
        ticks: {
          font: {
            size: 12,
            family: "'Inter', sans-serif",
          },
          color: '#4a5568',
        },
      },
    },
  };

  const dualAxisOptions = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    layout: {
      padding: {
        top: 10,
        bottom: 10,
        left: 10,
        right: 10,
      },
    },
    plugins: {
      legend: {
        position: 'top',
        align: 'center',
        labels: {
          font: {
            size: 13,
            weight: '500',
            family: "'Inter', sans-serif",
          },
          padding: 18,
          usePointStyle: true,
          pointStyle: 'circle',
          boxWidth: 12,
          boxHeight: 12,
          color: '#2d3748',
        },
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.85)',
        padding: 14,
        titleFont: {
          size: 14,
          weight: '600',
          family: "'Inter', sans-serif",
        },
        bodyFont: {
          size: 13,
          family: "'Inter', sans-serif",
        },
        cornerRadius: 10,
        displayColors: true,
        borderColor: 'rgba(255, 255, 255, 0.1)',
        borderWidth: 1,
      },
    },
    scales: {
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: {
          display: true,
          text: 'Pressure (bar)',
          font: {
            size: 13,
            weight: '600',
            family: "'Inter', sans-serif",
          },
          color: '#e53e3e',
          padding: {
            top: 5,
            bottom: 5,
          },
        },
        grid: {
          color: 'rgba(229, 62, 62, 0.12)',
          drawBorder: false,
        },
        ticks: {
          font: {
            size: 12,
            family: "'Inter', sans-serif",
          },
          color: '#4a5568',
        },
      },
      y1: {
        type: 'linear',
        display: true,
        position: 'right',
        title: {
          display: true,
          text: 'Temperature (°C)',
          font: {
            size: 13,
            weight: '600',
            family: "'Inter', sans-serif",
          },
          color: '#3182ce',
          padding: {
            top: 5,
            bottom: 5,
          },
        },
        grid: {
          drawOnChartArea: false,
          drawBorder: false,
        },
        ticks: {
          font: {
            size: 12,
            family: "'Inter', sans-serif",
          },
          color: '#4a5568',
        },
      },
      x: {
        grid: {
          display: false,
          drawBorder: false,
        },
        ticks: {
          font: {
            size: 12,
            family: "'Inter', sans-serif",
          },
          color: '#4a5568',
        },
      },
    },
  };

  const pieOptions = {
    responsive: true,
    maintainAspectRatio: false,
    layout: {
      padding: {
        top: 20,
        bottom: 20,
        left: 20,
        right: 20,
      },
    },
    plugins: {
      legend: {
        position: 'bottom',
        align: 'center',
        fullSize: true,
        labels: {
          font: {
            size: 13,
            weight: '500',
            family: "'Inter', sans-serif",
          },
          padding: 15,
          usePointStyle: true,
          pointStyle: 'circle',
          boxWidth: 10,
          boxHeight: 10,
          color: '#2d3748',
          generateLabels: function(chart) {
            const data = chart.data;
            if (data.labels.length && data.datasets.length) {
              return data.labels.map((label, i) => {
                const value = data.datasets[0].data[i];
                const total = data.datasets[0].data.reduce((a, b) => a + b, 0);
                const percentage = ((value / total) * 100).toFixed(1);
                return {
                  text: `${label} (${value} - ${percentage}%)`,
                  fillStyle: data.datasets[0].backgroundColor[i],
                  strokeStyle: data.datasets[0].borderColor[i],
                  lineWidth: data.datasets[0].borderWidth,
                  hidden: false,
                  index: i,
                };
              });
            }
            return [];
          },
        },
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.85)',
        padding: 14,
        titleFont: {
          size: 14,
          weight: '600',
          family: "'Inter', sans-serif",
        },
        bodyFont: {
          size: 13,
          family: "'Inter', sans-serif",
        },
        cornerRadius: 10,
        displayColors: true,
        borderColor: 'rgba(255, 255, 255, 0.1)',
        borderWidth: 1,
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = context.parsed || 0;
            const total = context.dataset.data.reduce((a, b) => a + b, 0);
            const percentage = ((value / total) * 100).toFixed(1);
            return `${label}: ${value} (${percentage}%)`;
          },
        },
      },
    },
  };

  return (
    <div className="card">
      <h2>Data Visualization</h2>
      
      {/* Bar Chart - Flowrate */}
      <div className="chart-container">
        <h3>Flowrate by Equipment</h3>
        <div className="chart-wrapper">
          <div style={{ position: 'relative', height: '400px', width: '100%', maxWidth: '900px' }}>
            <Bar data={flowrateChartData} options={chartOptions} />
          </div>
        </div>
      </div>

      {/* Line Chart - Pressure and Temperature */}
      <div className="chart-container">
        <h3>Pressure and Temperature Trends</h3>
        <div className="chart-wrapper">
          <div style={{ position: 'relative', height: '400px', width: '100%', maxWidth: '900px' }}>
            <Line data={pressureTempChartData} options={dualAxisOptions} />
          </div>
        </div>
      </div>

      {/* Pie Chart - Type Distribution */}
      <div className="chart-container">
        <h3>Equipment Type Distribution</h3>
        <div className="pie-chart-wrapper">
          <div style={{ position: 'relative', height: '450px', width: '100%', maxWidth: '600px' }}>
            <Pie data={pieChartData} options={pieOptions} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default Charts;

