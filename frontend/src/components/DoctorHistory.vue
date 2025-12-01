<template>
  <div class="modal fade" id="doctorHistoryModal" tabindex="-1" ref="modalRef">
    <div class="modal-dialog modal-xl modal-dialog-scrollable modal-dialog-centered">
      <div class="modal-content border-0 shadow-lg">
        <div class="modal-header bg-primary text-white border-0">
          <div>
            <h5 class="modal-title fw-bold">
              <i class="bi bi-clock-history me-2"></i>My Appointment History
            </h5>
            <p class="mb-0 small opacity-75">View all your past appointments</p>
          </div>
          <button 
            type="button" 
            class="btn-close btn-close-white" 
            data-bs-dismiss="modal"
            aria-label="Close"
          ></button>
        </div>
        <div class="modal-body p-0">
          <!-- Table content -->
          <div class="container-fluid py-4">
            <div class="card shadow mb-4">
              <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between bg-primary text-white">
                <h5 class="m-0 fw-bold"> </h5>
                <button @click="downloadCSV" class="btn btn-sm btn-light text-primary fw-bold">
                  <i class="bi bi-download"></i> Export CSV
                </button>
              </div>
              <div class="card-body">
                <div class="table-responsive">
                  <table class="table table-hover align-middle">
                    <thead class="table-light">
                      <tr>
                        <th>Date</th>
                        <th>Time</th>
                        <th>Patient</th>
                        <th>Status</th>
                        <th>Diagnosis</th>
                        <th>Prescription</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="appt in history" :key="appt.appointment_id">
                        <td>{{ appt.date }}</td>
                        <td>{{ appt.time }}</td>
                        <td class="fw-bold">{{ appt.patient_name }}</td>
                        <td>
                          <span :class="getStatusBadge(appt.status)">
                            {{ appt.status }}
                          </span>
                        </td>
                        <td class="text-truncate" style="max-width: 150px;" :title="appt.diagnosis">
                          {{ appt.diagnosis || '-' }}
                        </td>
                        <td class="text-truncate" style="max-width: 150px;" :title="appt.prescription">
                          {{ appt.prescription || '-' }}
                        </td>
                      </tr>
                      <tr v-if="history.length === 0">
                        <td colspan="6" class="text-center text-muted py-4">
                          No past appointments found.
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap';

export default {
  name: 'DoctorHistory',
  data() {
    return {
      history: [],
      modalInstance: null
    };
  },
  methods: {
    // Public method to open modal (called from DoctorDashboard)
    open() {
      this.fetchHistory();  // Refresh data every time
      this.modalInstance.show();
    },

    // 1. Fetch History
    async fetchHistory() {
      try {
        const res = await this.$axios.get('/api/doctor/history');
        this.history = res.data;
      } catch (err) {
        console.error("Error loading history", err);
      }
    },

    // 2. Client-Side CSV Export
    downloadCSV() {
      if (this.history.length === 0) {
        alert("No data to export");
        return;
      }

      // Define Headers
      const headers = ['Date', 'Time', 'Patient', 'Status', 'Diagnosis', 'Prescription', 'Notes'];
      
      // Map Data to CSV Format
      const rows = this.history.map(row => [
        row.date,
        row.time,
        `"${row.patient_name}"`, // Quote strings to handle commas in names
        row.status,
        `"${row.diagnosis || ''}"`,
        `"${row.prescription || ''}"`,
        `"${row.notes || ''}"`
      ]);

      // Combine Header + Rows
      const csvContent = [
        headers.join(','), 
        ...rows.map(r => r.join(','))
      ].join('\n');

      // Create Blob and Download
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'my_appointment_history.csv');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    },

    // Helper
    getStatusBadge(status) {
      return {
        'booked': 'badge bg-warning text-dark',
        'completed': 'badge bg-success',
        'cancelled': 'badge bg-danger',
        'in_progress': 'badge bg-primary'
      }[status] || 'badge bg-secondary';
    }
  },
  mounted() {
    this.modalInstance = new Modal(this.$refs.modalRef);
  }
};
</script>

<style scoped>
.text-truncate {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>