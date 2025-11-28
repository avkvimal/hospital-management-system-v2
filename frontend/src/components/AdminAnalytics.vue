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
      stats: { doctors: 12, patients: 342, appointments: 89 },
      lineData: {
        labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
        datasets: [{
          label: 'Appointments',
          data: [65, 78, 82, 89],
          borderColor: '#0d6efd',
          tension: 0.4
        }]
      },
      doughnutData: {
        labels: ['Cardiology', 'Neurology', 'Oncology', 'Dermatology'],
        datasets: [{
          data: [30, 25, 20, 25],
          backgroundColor: ['#0d6efd', '#198754', '#dc3545', '#ffc107']
        }]
      },
      chartOptions: { responsive: true, maintainAspectRatio: false }
    }
  },
  methods: {
    async exportPDF() {
      const element = this.$refs.pdfContent
      const canvas = await html2canvas(element)
      const imgData = canvas.toDataURL('image/png')
      const pdf = new jsPDF()
      pdf.addImage(imgData, 'PNG', 10, 10)
      pdf.save('HMS_Monthly_Report.pdf')
    }
  }
}
</script>

<style scoped>
canvas { height: 300px !important; }
</style>