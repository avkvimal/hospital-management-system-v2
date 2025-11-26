<template>
  <div class="container-fluid py-4">
    
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="text-primary">
        <i class="bi bi-heart-pulse-fill"></i> Welcome <span> {{ $store.state.name || 'doctor' }}</span>!
      </h2>
      
      <div class="card shadow-sm border-0">
        <div class="card-body py-2 px-3 d-flex align-items-center">
          <span class="me-2 fw-bold">Status:</span>
          <div class="form-check form-switch mb-0">
            <input 
              class="form-check-input" 
              type="checkbox" 
              id="availabilitySwitch"
              v-model="isAvailable" 
              @change="toggleAvailability"
            >
            <label class="form-check-label" for="availabilitySwitch">
              {{ isAvailable ? 'Available for Booking' : 'Not Available' }}
            </label>
          </div>
        </div>
      </div>
    </div>

    <div class="row">
      <div class="col-12">
        <div class="card shadow">
          <div class="card-header bg-primary text-white">
            <h5 class="mb-0">Upcoming Appointments</h5>
          </div>
          <div class="card-body">
            <div class="table-responsive">
              <table class="table table-hover align-middle">
                <thead class="table-light">
                  <tr>
                    <th>Time</th>
                    <th>Patient Name</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="appt in appointments" :key="appt.id">
                    <td>
                      <div class="fw-bold">{{ appt.date }}</div>
                      <small class="text-muted">{{ appt.time }}</small>
                    </td>
                    <td>{{ appt.patient_name }}</td>
                    <td><span class="badge bg-warning text-dark">{{ appt.status }}</span></td>
                    <td>
                      <<button class="btn btn-sm btn-info me-2 text-white" @click="viewPatientHistory(appt.patient_id)">
                        <i class="bi bi-clock-history"></i> History
                      </button>
                      <button class="btn btn-sm btn-success me-2" @click="openTreatmentModal(appt)">
                        <i class="bi bi-stethoscope"></i> Attend
                      </button>
                      <button class="btn btn-sm btn-outline-danger" @click="cancelAppointment(appt.id)">
                        <i class="bi bi-x-circle"></i> Cancel
                      </button>
                    </td>
                  </tr>
                  <tr v-if="appointments.length === 0">
                    <td colspan="4" class="text-center py-4 text-muted">
                      No pending appointments for today.
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="treatmentModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header bg-success text-white">
            <h5 class="modal-title">Consultation: {{ currentAppt.patient_name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitTreatment">
              
              <div class="mb-3">
                <label class="form-label fw-bold">Diagnosis</label>
                <textarea v-model="treatmentForm.diagnosis" class="form-control" rows="2" required placeholder="e.g. Viral Fever"></textarea>
              </div>

              <div class="mb-3">
                <label class="form-label fw-bold">Prescription</label>
                <textarea v-model="treatmentForm.prescription" class="form-control" rows="3" required placeholder="e.g. Paracetamol 500mg (1-0-1) for 3 days"></textarea>
              </div>

              <div class="mb-3">
                <label class="form-label">Internal Notes (Optional)</label>
                <textarea v-model="treatmentForm.notes" class="form-control" rows="2"></textarea>
              </div>

              <div class="alert alert-info small">
                <i class="bi bi-info-circle"></i> Submitting this form will mark the appointment as <strong>Completed</strong>.
              </div>

              <div class="modal-footer px-0 pb-0">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                <button type="submit" class="btn btn-success">Complete Consultation</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="historyModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Patient Medical History</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <ul class="list-group">
              <li class="list-group-item" v-for="record in patientHistory" :key="record.appointment_id">
                <div class="d-flex justify-content-between">
                  <span class="fw-bold">{{ record.date }}</span>
                  <span class="badge bg-secondary">{{ record.status }}</span>
                </div>
                <p class="mb-1 mt-2"><strong>Diagnosis:</strong> {{ record.diagnosis }}</p>
                <p class="mb-0 text-muted small"><strong>Rx:</strong> {{ record.prescription }}</p>
              </li>
            </ul>
            <div v-if="patientHistory.length === 0" class="text-center text-muted">
              No previous history found for this patient.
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

export default {
  name: 'DoctorDashboard',
  data() {
    return {
      appointments: [],
      isAvailable: true,
      patientHistory: [],
      
      // Treatment Modal Data
      currentAppt: {}, 
      treatmentForm: {
        diagnosis: '',
        prescription: '',
        notes: ''
      }
    }
  },
  methods: {
    // 1. Load Dashboard Data
    async fetchDashboard() {
      try {
        // Note: We don't send doctor_id. The backend extracts it from the Token.
        const res = await axios.get('http://127.0.0.1:5000/api/doctor/dashboard', {
          headers: { Authorization: this.$store.state.token }
        });
        this.appointments = res.data;
      } catch (err) { console.error("Error loading dashboard", err); }
    },

    // 2. Toggle Availability
    async toggleAvailability() {
      try {
        await axios.put('http://127.0.0.1:5000/api/doctor/availability', 
          { is_available: this.isAvailable },
          { headers: { Authorization: this.$store.state.token } }
        );
      } catch (err) { alert("Failed to update status"); }
    },

    // Open Treatment Modal
    openTreatmentModal(appt) {
      this.currentAppt = appt;
      this.treatmentForm = { diagnosis: '', prescription: '', notes: '' }; // Reset form
      const modal = new Modal(document.getElementById('treatmentModal'));
      modal.show();
    },

    // Submit Treatment & Complete
    async submitTreatment() {
      try {
        // Step A: Save Treatment Data
        await axios.post(`http://127.0.0.1:5000/api/doctor/appointment/${this.currentAppt.id}/treatment`, 
          this.treatmentForm,
          { headers: { Authorization: this.$store.state.token } }
        );

        // Step B: Mark Appointment as Completed
        await axios.put(`http://127.0.0.1:5000/api/doctor/appointment/${this.currentAppt.id}/status`, 
          { status: 'completed' },
          { headers: { Authorization: this.$store.state.token } }
        );

        // Close Modal
        const modalElement = document.getElementById('treatmentModal');
        const modalInstance = Modal.getInstance(modalElement);
        modalInstance.hide();

        alert("Consultation Completed!");
        this.fetchDashboard(); // Refresh list

      } catch (err) {
        alert("Error saving treatment details.");
      }
    },

    // 5. View History 
    async viewPatientHistory(patientId) {
      try {
        const res = await axios.get(`http://127.0.0.1:5000/api/doctor/patient/${patientId}/history`, {
          headers: { Authorization: this.$store.state.token }
        });
        
        this.patientHistory = res.data;

        // Open the Modal
        const modal = new Modal(document.getElementById('historyModal'));
        modal.show();

      } catch (err) {
        console.error(err);
        alert("Failed to load history. Does the backend route exist?");
      }
    },

    async cancelAppointment(id) {
      if(!confirm("Cancel this appointment?")) return;
      try {
        await axios.put(`http://127.0.0.1:5000/api/doctor/appointment/${id}/status`, 
          { status: 'cancelled' },
          { headers: { Authorization: this.$store.state.token } }
        );
        this.fetchDashboard();
      } catch (err) { alert("Failed to cancel"); }
    }
  },
  mounted() {
    this.fetchDashboard();
  }
}
</script>