<template>
  <div class="card shadow mb-4">
    <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between bg-white">
      <h5 class="m-0 font-weight-bold text-primary">All Appointments History</h5>
      <button @click="exportCSV" class="btn btn-sm btn-success shadow-sm">
        <i class="bi bi-file-earmark-spreadsheet"></i> Export CSV
      </button>
    </div>

    <div class="card-body">
      <div class="table-responsive">
        <table class="table table-bordered table-hover" width="100%" cellspacing="0">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Date & Time</th>
              <th>Doctor</th>
              <th>Patient</th>
              <th>Status</th>
              <th>Diagnosis</th>
              <th>Prescription</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="appt in history" :key="appt.appointment_id">
              <td>#{{ appt.appointment_id }}</td>
              <td>
                <div>{{ appt.date }}</div>
                <small class="text-muted">{{ appt.time }}</small>
              </td>
              <td>
                <span class="fw-bold">{{ appt.doctor_name }}</span><br>
                <small class="text-muted">{{ appt.department }}</small>
              </td>
              <td>{{ appt.patient_name }}</td>
              <td>
                <span :class="{
                  'badge bg-warning': appt.status === 'booked',
                  'badge bg-success': appt.status === 'completed',
                  'badge bg-danger': appt.status === 'cancelled',
                  'badge bg-primary': appt.status === 'in_progress'
                }">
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
            <tr v-if="loading">
              <td colspan="7" class="text-center py-4">
                <div class="spinner-border text-primary" role="status">
                  <span class="visually-hidden">Loading...</span>
                </div>
              </td>
            </tr>
            <tr v-else-if="history.length === 0">
              <td colspan="7" class="text-center text-muted py-4">
                No appointment history found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>


export default {
  name: 'AdminHistory',
  data() {
    return {
      history: [],
      loading: false
    };
  },
  methods: {
    async fetchHistory() {
      this.loading = true;
      try {
        const res = await this.$axios.get('/api/admin/appointments/history');
        this.history = res.data;
      } catch (err) {
        console.error("Failed to load history", err);
      } finally {
        this.loading = false;
      }
    },

    // SECURE CSV DOWNLOAD 
    async exportCSV() {
      try {
        const response = await this.$axios.get('/api/admin/export/appointments/csv', {
          responseType: 'blob' // Tell Axios we expect a binary file
        });

        // Create a fake link to force download
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', 'appointments_history.csv');
        document.body.appendChild(link);
        link.click();
        
        // Clean up
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url); // Free up memory
      } catch (err) {
        alert("Failed to export CSV. Are you an Admin?");
        console.error("CSV export error:", err);
      }
    }
  },
  mounted() {
    this.fetchHistory();
  }
}
</script>

<style scoped>
/* Ensure long text doesn't break the table layout */
.text-truncate {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>