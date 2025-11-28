<template>
  <div class="container-fluid py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="text-success">
        <i class="bi bi-person-circle"></i> Welcome <span>{{ $store.state.name || 'Doctor' }}</span> !
      </h2>
      <div class="d-flex gap-2">
        <button class="btn btn-outline-success btn-lg shadow-sm" @click="openAvailabilityModal">
          <i class="bi bi-calendar-check"></i> Set Availability
        </button>
        <button class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#historyModal">
          <i class="bi bi-journal-medical"></i> Appointment History
        </button>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-12">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-0">
            <h5 class="mb-0 text-success">
              <i class="bi bi-calendar-event"></i> Upcoming Appointments
            </h5>
          </div>
          <div class="card-body">
            <div v-if="upcomingAppointments.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-calendar-x display-4"></i>
              <p class="mt-3 fs-5">No upcoming appointments scheduled.</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle">
                <thead class="table-light">
                  <tr>
                    <th>Patient</th>
                    <th>Date & Time</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="appt in upcomingAppointments" :key="appt.id">
                    <td>
                      <strong>{{ appt.patient_name }}</strong>
                      <br><small class="text-muted">{{ appt.patient_email }}</small>
                    </td>
                    <td>
                      <div class="fw-bold">{{ formatDate(appt.date) }}</div>
                      <div><i class="bi bi-clock"></i> {{ appt.time }}</div>
                    </td>
                    <td>
                      <span class="badge px-3 py-2" :class="getStatusBadge(appt.status)">
                        {{ appt.status.replace('_', ' ').toUpperCase() }}
                      </span>
                    </td>
                    <td>
                      <div class="btn-group btn-group-sm" role="group">
                        <button v-if="appt.status === 'booked'" class="btn btn-outline-success" @click="startAppointment(appt.id)">
                          <i class="bi bi-play-circle"></i> Start
                        </button>
                        
                        <button v-if="appt.status === 'in_progress'" class="btn btn-success" @click="openTreatmentModal(appt)">
                          <i class="bi bi-clipboard-pulse"></i> Treat/Complete
                        </button>
                        
                        <button v-if="appt.status !== 'completed' && appt.status !== 'cancelled'" 
                                class="btn btn-outline-danger" @click="cancelAppointment(appt.id)">
                          <i class="bi bi-x-circle"></i>
                        </button>

                        <button class="btn btn-outline-primary" @click="viewPatientHistory(appt.patient_id)" 
                                data-bs-toggle="modal" data-bs-target="#historyModal">
                          <i class="bi bi-clock-history"></i> History
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-lg-6">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-success">Assigned Patients (Today)</h5>
          </div>
          <div class="card-body">
            <div v-if="todayPatients.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-people display-4"></i>
              <p>No patients assigned today.</p>
            </div>
            <ul v-else class="list-group list-group-flush">
              <li v-for="p in todayPatients" :key="p.id" class="list-group-item d-flex justify-content-between align-items-center">
                <div>
                  <strong>{{ p.name }}</strong><br>
                  <small>{{ p.mobile }}</small>
                </div>
                <button class="btn btn-sm btn-outline-primary" @click="viewPatientHistory(p.id)" data-bs-toggle="modal" data-bs-target="#historyModal">
                  View History
                </button>
              </li>
            </ul>
          </div>
        </div>
      </div>

      <div class="col-lg-6">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-success">Quick Stats</h5>
          </div>
          <div class="card-body text-center py-5">
            <div class="row text-center">
              <div class="col-6">
                <h2 class="text-primary fw-bold">{{ totalAppointments }}</h2>
                <p class="text-muted">Total Appts</p>
              </div>
              <div class="col-6">
                <h2 class="text-success fw-bold">{{ completedToday }}</h2>
                <p class="text-muted">Completed Today</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <DoctorAvailabilityModal ref="availabilityModal" @availability-updated="fetchDashboard" />

    <div class="modal fade" id="treatmentModal" tabindex="-1" ref="treatmentModalRef">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header bg-success text-white">
            <h5 class="modal-title">Complete Treatment</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="saveTreatment">
              <div class="mb-3">
                <label class="form-label fw-bold">Diagnosis</label>
                <input v-model="treatmentForm.diagnosis" type="text" class="form-control" required placeholder="e.g. Viral Fever">
              </div>
              <div class="mb-3">
                <label class="form-label fw-bold">Prescription</label>
                <textarea v-model="treatmentForm.prescription" class="form-control" rows="3" required placeholder="e.g. Paracetamol 500mg BID"></textarea>
              </div>
              <div class="mb-3">
                <label class="form-label fw-bold">Additional Notes</label>
                <textarea v-model="treatmentForm.notes" class="form-control" rows="2"></textarea>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            <button type="button" class="btn btn-success" @click="saveTreatment">Complete & Save</button>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="historyModal" tabindex="-1">
      <div class="modal-dialog modal-lg modal-dialog-scrollable">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Patient History</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div v-if="selectedPatientHistory.length === 0" class="text-center text-muted">
              No previous medical records found.
            </div>
            <div v-else class="list-group">
              <div v-for="record in selectedPatientHistory" :key="record.id" class="list-group-item">
                <div class="d-flex w-100 justify-content-between">
                  <h6 class="mb-1 text-primary">{{ record.diagnosis }}</h6>
                  <small>{{ formatDate(record.date) }}</small>
                </div>
                <p class="mb-1"><strong>Rx:</strong> {{ record.prescription }}</p>
                <small class="text-muted">Dr. {{ record.doctor_name }}</small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import axios from 'axios';
import { Modal } from 'bootstrap';
import DoctorAvailabilityModal from './DoctorAvailabilityModal.vue'; // Ensure path matches your file structure

export default {
  name: 'DoctorDashboard',
  components: {
    DoctorAvailabilityModal
  },
  data() {
    return {
      upcomingAppointments: [],
      todayPatients: [],
      selectedPatientHistory: [],
      currentDoctorName: '',
      totalAppointments: 0,
      completedToday: 0,
      
      // Treatment Logic
      currentAppointmentId: null,
      treatmentForm: { diagnosis: '', prescription: '', notes: '' },
      treatmentModalInstance: null,
    };
  },
  async mounted() {
    this.treatmentModalInstance = new Modal(this.$refs.treatmentModalRef);
    await this.fetchDashboard();
    this.fetchDoctorName();
  },
  methods: {
    // === Modal Controllers ===
    openAvailabilityModal() {
      // Calls the method inside the Child Component
      this.$refs.availabilityModal.open(); 
    },

    openTreatmentModal(appt) {
      this.currentAppointmentId = appt.id;
      // Reset form
      this.treatmentForm = { diagnosis: '', prescription: '', notes: '' };
      this.treatmentModalInstance.show();
    },

    // === API Calls ===
    async fetchDashboard() {
      try {
        const token = this.$store.state.token;
        const config = { headers: { 'Authentication-Token': token } }; // Flask-Security uses Authentication-Token usually, check your backend
        
        // Using Promise.all for parallel fetching
        const [apptRes, todayRes] = await Promise.all([
          axios.get('/api/doctor/appointments', config), // Fetches all active appointments
          axios.get('/api/doctor/patients/today', config)
        ]);

        this.upcomingAppointments = apptRes.data;
        this.todayPatients = todayRes.data;
        
        // Calculate Stats locally
        this.totalAppointments = this.upcomingAppointments.length;
        const todayStr = new Date().toISOString().split('T')[0];
        this.completedToday = this.upcomingAppointments.filter(
          a => a.status === 'completed' && a.date.includes(todayStr)
        ).length;

      } catch (err) {
        console.error("Dashboard Load Error:", err);
      }
    },

    async fetchDoctorName() {
      // Fallback to Vuex store name if API fails or to avoid extra call
      this.currentDoctorName = this.$store.state.user?.name || 'Doctor';
    },

    // === Actions ===
    async startAppointment(id) {
      try {
        await axios.put(`/api/appointment/${id}/status`, 
          { status: 'in_progress' }, 
          { headers: { 'Authentication-Token': this.$store.state.token } }
        );
        this.fetchDashboard(); // Refresh UI
      } catch (err) {
        alert('Error starting appointment');
      }
    },

    async cancelAppointment(id) {
      if (!confirm('Are you sure you want to cancel this appointment?')) return;
      try {
        await axios.put(`/api/appointment/${id}/status`, 
          { status: 'cancelled' }, 
          { headers: { 'Authentication-Token': this.$store.state.token } }
        );
        this.fetchDashboard();
      } catch (err) {
        alert('Error cancelling appointment');
      }
    },

    async saveTreatment() {
        if (!this.treatmentForm.diagnosis || !this.treatmentForm.prescription) {
            alert("Diagnosis and Prescription are required.");
            return;
        }

        try {
            // 1. Save Treatment
            await axios.post('/api/doctor/treatment', {
                appointment_id: this.currentAppointmentId,
                ...this.treatmentForm
            }, { headers: { 'Authentication-Token': this.$store.state.token } });

            // 2. Mark Appointment as Completed
            await axios.put(`/api/appointment/${this.currentAppointmentId}/status`, 
                { status: 'completed' }, 
                { headers: { 'Authentication-Token': this.$store.state.token } }
            );

            this.treatmentModalInstance.hide();
            this.fetchDashboard();
            alert('Treatment saved and appointment completed!');
        } catch (err) {
            console.error(err);
            alert('Failed to save treatment.');
        }
    },

    async viewPatientHistory(patientId) {
      try {
        const res = await axios.get(`/api/patient/${patientId}/history`, {
          headers: { 'Authentication-Token': this.$store.state.token }
        });
        this.selectedPatientHistory = res.data;
      } catch (err) {
        console.error(err);
        this.selectedPatientHistory = [];
      }
    },

    // === Helpers ===
    formatDate(dateStr) {
        if(!dateStr) return '';
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
    },
    getStatusBadge(status) {
      const map = {
        booked: 'bg-primary',
        in_progress: 'bg-warning text-dark',
        completed: 'bg-success',
        cancelled: 'bg-danger'
      };
      return map[status] || 'bg-secondary';
    }
  }
};
</script>

<style scoped>
.btn-lg { padding: 0.75rem 1.5rem; font-weight: 600; }
.card { border-radius: 12px; }
.badge { font-size: 0.8rem; padding: 0.5em 1em; }
.table-hover tbody tr:hover {
    background-color: #f8f9fa;
}
</style>