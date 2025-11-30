<template>
  <div class="container-fluid py-4 bg-light min-vh-100">
    <!-- Page Header -->
    <div class="row mb-4">
      <div class="col">
        <div class="card shadow-sm border-0 bg-primary text-white">
          <div class="card-body p-4">
            <div class="row align-items-center">
              <div class="col">
                <h2 class="mb-1">
                  <i class="bi bi-graph-up-arrow me-2"></i>Analytics Dashboard
                </h2>
                <p class="mb-0 opacity-75">Monitor your hospital's performance metrics</p>
              </div>
              <div class="col-auto">
                <button @click="exportPDF" class="btn btn-light">
                  <i class="bi bi-file-earmark-pdf me-2"></i>Export Report
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Statistics Cards -->
    <div class="row g-3 mb-4">
      <div class="col-lg-4 col-md-6">
        <div class="card shadow-sm border-start border-primary border-4 h-100">
          <div class="card-body">
            <div class="row align-items-center">
              <div class="col-auto">
                <div class="bg-primary bg-opacity-10 rounded p-3">
                  <i class="bi bi-person-badge fs-1 text-primary"></i>
                </div>
              </div>
              <div class="col">
                <h3 class="mb-0 fw-bold">{{ stats.doctors }}</h3>
                <p class="text-muted mb-0">Total Doctors</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-4 col-md-6">
        <div class="card shadow-sm border-start border-success border-4 h-100">
          <div class="card-body">
            <div class="row align-items-center">
              <div class="col-auto">
                <div class="bg-success bg-opacity-10 rounded p-3">
                  <i class="bi bi-people fs-1 text-success"></i>
                </div>
              </div>
              <div class="col">
                <h3 class="mb-0 fw-bold">{{ stats.patients }}</h3>
                <p class="text-muted mb-0">Total Patients</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-4 col-md-6">
        <div class="card shadow-sm border-start border-warning border-4 h-100">
          <div class="card-body">
            <div class="row align-items-center">
              <div class="col-auto">
                <div class="bg-warning bg-opacity-10 rounded p-3">
                  <i class="bi bi-calendar-check fs-1 text-warning"></i>
                </div>
              </div>
              <div class="col">
                <h3 class="mb-0 fw-bold">{{ stats.appointments }}</h3>
                <p class="text-muted mb-0">Appointments This Month</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Charts Section -->
    <div class="row g-4">
      <!-- Line Chart -->
      <div class="col-lg-8">
        <div class="card shadow-sm border-0 h-100">
          <div class="card-header bg-white border-bottom">
            <div class="d-flex justify-content-between align-items-center">
              <div>
                <h5 class="mb-1 fw-bold">
                  <i class="bi bi-graph-up me-2 text-primary"></i>Appointment Trends
                </h5>
                <p class="text-muted mb-0 small">Last 30 days overview</p>
              </div>
              <span class="badge bg-primary">Monthly</span>
            </div>
          </div>
          <div class="card-body p-4">
            <canvas ref="lineChart" style="height: 300px;"></canvas>
          </div>
        </div>
      </div>

      <!-- Doughnut Chart -->
      <div class="col-lg-4">
        <div class="card shadow-sm border-0 h-100">
          <div class="card-header bg-white border-bottom">
            <h5 class="mb-1 fw-bold">
              <i class="bi bi-pie-chart me-2 text-success"></i>Department Demand
            </h5>
            <p class="text-muted mb-0 small">Distribution by specialty</p>
          </div>
          <div class="card-body p-4 text-center">
            <canvas ref="doughnutChart" style="height: 300px;"></canvas>
          </div>
        </div>
      </div>
    </div>

    <!-- Hidden for PDF Reference -->
    <div ref="pdfContent" class="d-none">
      <h4>Leopardo HMS - Monthly Report</h4>
      <p><strong>Date:</strong> {{ new Date().toLocaleDateString() }}</p>
      <p><strong>Total Doctors:</strong> {{ stats.doctors }}</p>
      <p><strong>Total Patients:</strong> {{ stats.patients }}</p>
      <p><strong>Appointments This Month:</strong> {{ stats.appointments }}</p>
    </div>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js';
import jsPDF from 'jspdf';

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
        const statsRes = await this.$axios.get('/api/admin/dashboard');
        this.stats = {
          doctors: statsRes.data.total_doctors || 0,
          patients: statsRes.data.total_patients || 0,
          appointments: statsRes.data.total_appointments || 0
        };

        const historyRes = await this.$axios.get('/api/admin/appointments/history');
        this.renderLineChart(historyRes.data);

        const deptRes = await this.$axios.get('/api/admin/departments/stats');
        this.renderDoughnutChart(deptRes.data);

      } catch (err) {
        console.error("Failed to fetch analytics:", err);
        this.renderLineChart([]);
        this.renderDoughnutChart([]);
      }
    },

    renderLineChart(appointments) {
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

      if (this.lineChartInstance) {
        this.lineChartInstance.destroy();
      }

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
            fill: true,
            pointBackgroundColor: '#0d6efd',
            pointBorderColor: '#fff',
            pointBorderWidth: 2,
            pointRadius: 5,
            pointHoverRadius: 7
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false }
          },
          scales: {
            y: {
              beginAtZero: true,
              ticks: { stepSize: 1 }
            }
          }
        }
      });
    },

    renderDoughnutChart(departments) {
      if (!departments || departments.length === 0) {
        departments = [{ name: 'No Data', appointment_count: 1 }];
      }

      const labels = departments.map(d => d.name);
      const data = departments.map(d => d.appointment_count || 0);
      const colors = ['#0d6efd', '#198754', '#dc3545', '#ffc107', '#6f42c1', '#20c997'];

      if (this.doughnutChartInstance) {
        this.doughnutChartInstance.destroy();
      }

      const ctx = this.$refs.doughnutChart.getContext('2d');
      this.doughnutChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: labels,
          datasets: [{
            data: data,
            backgroundColor: colors,
            borderWidth: 2,
            borderColor: '#fff'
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
          },
          cutout: '65%'
        }
      });
    },

    async exportPDF() {
      try {
        const pdf = new jsPDF('p', 'mm', 'a4');
        const pageWidth = pdf.internal.pageSize.getWidth();
        const pageHeight = pdf.internal.pageSize.getHeight();
        const margin = 15;
        
        // PAGE 1
        pdf.setFontSize(22);
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(13, 110, 253);
        pdf.text('Leopardo HMS - Monthly Report', pageWidth / 2, 25, { align: 'center' });
        
        pdf.setFontSize(11);
        pdf.setTextColor(100, 100, 100);
        pdf.setFont('helvetica', 'normal');
        pdf.text(`Generated: ${new Date().toLocaleDateString()}`, pageWidth / 2, 35, { align: 'center' });
        
        pdf.setDrawColor(200, 200, 200);
        pdf.line(margin, 40, pageWidth - margin, 40);
        
        pdf.setFillColor(240, 248, 255);
        pdf.roundedRect(margin, 50, pageWidth - 2 * margin, 50, 3, 3, 'F');
        
        pdf.setFontSize(14);
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(0, 0, 0);
        pdf.text('Key Statistics', margin + 5, 60);
        
        pdf.setFontSize(12);
        pdf.setFont('helvetica', 'normal');
        pdf.text(`Total Doctors: ${this.stats.doctors}`, margin + 10, 72);
        pdf.text(`Total Patients: ${this.stats.patients}`, margin + 10, 82);
        pdf.text(`Appointments This Month: ${this.stats.appointments}`, margin + 10, 92);
        
        // PAGE 2
        pdf.addPage();
        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(13, 110, 253);
        pdf.text('Appointment Trends (Last 30 Days)', margin, 20);
        
        if (this.lineChartInstance) {
          const lineCanvas = this.lineChartInstance.canvas;
          const lineImgData = lineCanvas.toDataURL('image/png', 1.0);
          pdf.addImage(lineImgData, 'PNG', margin, 30, pageWidth - 2 * margin, 120);
        }
        
        // PAGE 3
        pdf.addPage();
        pdf.setFontSize(16);
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(25, 135, 84);
        pdf.text('Department Demand Distribution', margin, 20);
        
        if (this.doughnutChartInstance) {
          const doughnutCanvas = this.doughnutChartInstance.canvas;
          const doughnutImgData = doughnutCanvas.toDataURL('image/png', 1.0);
          pdf.addImage(doughnutImgData, 'PNG', (pageWidth - 130) / 2, 30, 130, 130);
        }
        
        pdf.setFontSize(9);
        pdf.setTextColor(150, 150, 150);
        pdf.text('Generated by Leopardo HMS', pageWidth / 2, pageHeight - 10, { align: 'center' });
        
        pdf.save(`HMS_Monthly_Report_${new Date().toISOString().split('T')[0]}.pdf`);
        alert('PDF exported successfully!');
        
      } catch (err) {
        console.error("PDF export failed:", err);
        alert('Failed to export PDF');
      }
    }
  },

  mounted() {
    this.fetchAnalyticsData();
  },

  beforeUnmount() {
    if (this.lineChartInstance) this.lineChartInstance.destroy();
    if (this.doughnutChartInstance) this.doughnutChartInstance.destroy();
  }
}
</script>

<style scoped>
/* Minimal CSS only for canvas height - unavoidable */
canvas {
  max-height: 300px !important;
}
</style>
