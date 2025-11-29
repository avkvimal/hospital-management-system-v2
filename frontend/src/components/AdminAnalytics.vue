<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-lg-8">
        <div class="card shadow">
          <div class="card-header bg-primary text-white">
            <h5>Appointment Trends (Last 30 Days)</h5>
          </div>
          <div class="card-body">
            <canvas ref="lineChart" style="height: 300px;"></canvas>
          </div>
        </div>
      </div>

      <div class="col-lg-4">
        <div class="card shadow">
          <div class="card-header bg-success text-white">
            <h5>Department Demand</h5>
          </div>
          <div class="card-body">
            <canvas ref="doughnutChart" style="height: 300px;"></canvas>
          </div>
        </div>

        <div class="card shadow mt-4">
          <div class="card-header bg-info text-white d-flex justify-content-between">
            <h5>Monthly Report</h5>
            <button @click="exportPDF" class="btn btn-light btn-sm">
              <i class="bi bi-file-earmark-pdf"></i> Export PDF
            </button>
          </div>
          <div class="card-body" ref="pdfContent">
            <h4>Leopardo HMS - Monthly Report</h4>
            <p><strong>Date:</strong> {{ new Date().toLocaleDateString() }}</p>
            <p><strong>Total Doctors:</strong> {{ stats.doctors }}</p>
            <p><strong>Total Patients:</strong> {{ stats.patients }}</p>
            <p><strong>Appointments This Month:</strong> {{ stats.appointments }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js';
import html2canvas from 'html2canvas';
import jsPDF from 'jspdf';

// Register Chart.js components
Chart.register(...registerables);

export default {
  name: 'AdminAnalytics',
  data() {
    return {
      stats: { doctors: 0, patients: 0, appointments: 0 },
      lineChartInstance: null,
      doughnutChartInstance: null
    }
  },

  methods: {
    async fetchAnalyticsData() {
      try {
        // 1. Get Dashboard Stats
        const statsRes = await this.$axios.get('/api/admin/dashboard');
        this.stats = {
          doctors: statsRes.data.total_doctors || 0,
          patients: statsRes.data.total_patients || 0,
          appointments: statsRes.data.total_appointments || 0
        };

        // 2. Get Appointment History for Trends
        const historyRes = await this.$axios.get('/api/admin/appointments/history');
        this.renderLineChart(historyRes.data);

        // 3. Get Department Demand
        const deptRes = await this.$axios.get('/api/admin/departments/stats');
        this.renderDoughnutChart(deptRes.data);

      } catch (err) {
        console.error("Failed to fetch analytics:", err);
        // Render empty charts with placeholder data
        this.renderLineChart([]);
        this.renderDoughnutChart([]);
      }
    },

    renderLineChart(appointments) {
      // Process appointment trends
      const weeks = ['Week 1', 'Week 2', 'Week 3', 'Week 4'];
      const counts = [0, 0, 0, 0];

      const today = new Date();
      appointments.forEach(apt => {
        const aptDate = new Date(apt.date);
        const daysDiff = Math.floor((today - aptDate) / (1000 * 60 * 60 * 24));
        
        if (daysDiff < 7) counts[3]++;
        else if (daysDiff < 14) counts[2]++;
        else if (daysDiff < 21) counts[1]++;
        else if (daysDiff < 30) counts[0]++;
      });

      // Destroy existing chart if exists
      if (this.lineChartInstance) {
        this.lineChartInstance.destroy();
      }

      // Create new chart
      const ctx = this.$refs.lineChart.getContext('2d');
      this.lineChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
          labels: weeks,
          datasets: [{
            label: 'Appointments',
            data: counts,
            borderColor: '#0d6efd',
            backgroundColor: 'rgba(13, 110, 253, 0.1)',
            tension: 0.4,
            fill: true
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: true,
              position: 'bottom'
            },
            title: {
              display: false
            }
          },
          scales: {
            y: {
              beginAtZero: true,
              ticks: {
                stepSize: 1
              }
            }
          }
        }
      });
    },

    renderDoughnutChart(departments) {
      // Check if data exists
      if (!departments || departments.length === 0) {
        departments = [{ name: 'No Data', appointment_count: 1 }];
      }

      const labels = departments.map(d => d.name);
      const data = departments.map(d => d.appointment_count || 0);
      const colors = ['#0d6efd', '#198754', '#dc3545', '#ffc107', '#6f42c1', '#20c997'];

      // Destroy existing chart if exists
      if (this.doughnutChartInstance) {
        this.doughnutChartInstance.destroy();
      }

      // Create new chart
      const ctx = this.$refs.doughnutChart.getContext('2d');
      this.doughnutChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: labels,
          datasets: [{
            data: data,
            backgroundColor: colors
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: true,
              position: 'bottom'
            }
          }
        }
      });
    },

    async exportPDF() {
      try {
        const element = this.$refs.pdfContent;
        const canvas = await html2canvas(element);
        const imgData = canvas.toDataURL('image/png');
        const pdf = new jsPDF();
        
        const imgWidth = 190;
        const imgHeight = (canvas.height * imgWidth) / canvas.width;
        pdf.addImage(imgData, 'PNG', 10, 10, imgWidth, imgHeight);
        
        pdf.save(`HMS_Monthly_Report_${new Date().toISOString().split('T')[0]}.pdf`);
        
        alert('PDF exported successfully!');
      } catch (err) {
        console.error("PDF export failed:", err);
        alert("Failed to export PDF");
      }
    }
  },

  mounted() {
    this.fetchAnalyticsData();
  },

  beforeUnmount() {
    // Clean up chart instances
    if (this.lineChartInstance) {
      this.lineChartInstance.destroy();
    }
    if (this.doughnutChartInstance) {
      this.doughnutChartInstance.destroy();
    }
  }
}
</script>

<style scoped>
canvas {
  max-height: 300px !important;
}
</style>
