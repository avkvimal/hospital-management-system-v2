<template>
  <div class="container-fluid py-4">
    <div class="row">
      <div class="col-lg-8">
        <div class="card shadow">
          <div class="card-header bg-primary text-white">
            <h5>Appointment Trends (Last 30 Days)</h5>
          </div>
          <div class="card-body">
            <line-chart :chart-data="lineData" :options="chartOptions" />
          </div>
        </div>
      </div>

      <div class="col-lg-4">
        <div class="card shadow">
          <div class="card-header bg-success text-white">
            <h5>Department Demand</h5>
          </div>
          <div class="card-body">
            <doughnut-chart :chart-data="doughnutData" />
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
import { Line as LineChart, Doughnut as DoughnutChart } from 'vue-chartjs'
import { Chart as ChartJS, Title, Tooltip, Legend, LineElement, PointElement, CategoryScale, LinearScale, ArcElement } from 'chart.js'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'

ChartJS.register(Title, Tooltip, Legend, LineElement, PointElement, CategoryScale, LinearScale, ArcElement)

export default {
  components: { LineChart, DoughnutChart },
  data() {
    return {
      stats: { doctors: 0, patients: 0, appointments: 0 },
      lineData: {
        labels: [],
        datasets: [{
          label: 'Appointments',
          data: [],
          borderColor: '#0d6efd',
          tension: 0.4,
          fill: false
        }]
      },
      doughnutData: {
        labels: [],
        datasets: [{
          data: [],
          backgroundColor: ['#0d6efd', '#198754', '#dc3545', '#ffc107', '#6f42c1', '#20c997']
        }]
      },
      chartOptions: { 
        responsive: true, 
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            position: 'bottom'
          }
        }
      }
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
        this.processAppointmentTrends(historyRes.data);

        // 3. Get Department Demand
        const deptRes = await this.$axios.get('/api/admin/departments/stats');
        this.processDepartmentData(deptRes.data);

      } catch (err) {
        console.error("Failed to fetch analytics:", err);
      }
    },

    processAppointmentTrends(appointments) {
      // Group appointments by week
      const weeks = ['Week 1', 'Week 2', 'Week 3', 'Week 4'];
      const counts = [0, 0, 0, 0];

      // Simple grouping: divide appointments by 4 weeks
      const today = new Date();
      appointments.forEach(apt => {
        const aptDate = new Date(apt.date);
        const daysDiff = Math.floor((today - aptDate) / (1000 * 60 * 60 * 24));
        
        if (daysDiff < 7) counts[3]++;
        else if (daysDiff < 14) counts[2]++;
        else if (daysDiff < 21) counts[1]++;
        else if (daysDiff < 30) counts[0]++;
      });

      this.lineData = {
        labels: weeks,
        datasets: [{
          label: 'Appointments',
          data: counts,
          borderColor: '#0d6efd',
          tension: 0.4,
          fill: false
        }]
      };
    },

    processDepartmentData(departments) {
      if (!departments || departments.length === 0) {
        // Fallback to default data if API not ready
        this.doughnutData = {
          labels: ['No Data'],
          datasets: [{ data: [1], backgroundColor: ['#dee2e6'] }]
        };
        return;
      }

      const labels = departments.map(d => d.name);
      const data = departments.map(d => d.appointment_count || 0);

      this.doughnutData = {
        labels: labels,
        datasets: [{
          data: data,
          backgroundColor: ['#0d6efd', '#198754', '#dc3545', '#ffc107', '#6f42c1', '#20c997']
        }]
      };
    },

    async exportPDF() {
      try {
        const element = this.$refs.pdfContent;
        const canvas = await html2canvas(element);
        const imgData = canvas.toDataURL('image/png');
        const pdf = new jsPDF();
        
        // Add image with better sizing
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
  }
}
</script>

<style scoped>
canvas { height: 300px !important; }
</style>