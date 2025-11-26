<template>
  <div class="container-fluid py-4">
    
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="text-primary">
        <i class="bi bi-person-circle"></i> Welcome <span class="fw-bold">{{ $store.state.name || 'Patient' }}</span>
      </h2>
      <button class="btn btn-outline-primary" @click="fetchHistory" data-bs-toggle="modal" data-bs-target="#historyModal">
        <i class="bi bi-journal-medical"></i> My Medical History
      </button>
    </div>

    <div class="row">
      <div class="col-lg-8 mb-4">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-primary">Your Appointments</h5>
          </div>
          <div class="card-body">
            <div v-if="appointments.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-calendar-x display-4"></i>
              <p class="mt-2">No upcoming appointments.</p>
            </div>
            
            <div class="list-group list-group-flush" v-else>
              <div v-for="appt in appointments" :key="appt.id" class="list-group-item d-flex justify-content-between align-items-center">
                <div>
                  <h6 class="mb-0 text-primary">{{ appt.doctor_name }}</h6>
                  <small class="text-muted">{{ appt.department }}</small>
                  <div class="mt-1">
                    <span class="badge bg-light text-dark border me-2">
                      <i class="bi bi-calendar-event"></i> {{ appt.date }}
                    </span>
                    <span class="badge bg-light text-dark border">
                      <i class="bi bi-clock"></i> {{ appt.time }}
                    </span>
                  </div>
                </div>
                
                <div class="text-end">
                  <span 
                    class="badge mb-2 d-block"
                    :class="getStatusBadge(appt.status)"
                  >
                    {{ appt.status }}
                  </span>
                  
                  <button 
                    v-if="appt.status === 'booked'" 
                    class="btn btn-sm btn-outline-danger" 
                    @click="cancelAppointment(appt.id)"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-4 mb-4">
        <div class="card shadow-sm mb-4">
          <div class="card-header bg-primary text-white">
            <h5 class="mb-0">Book New Appointment</h5>
          </div>
          <div class="card-body">
            <p class="small text-muted">Select a department to find doctors:</p>
            
            <div class="d-grid gap-2">
              <button 
                v-for="dept in departments" 
                :key="dept.id" 
                class="btn btn-outline-primary text-start d-flex justify-content-between align-items-center"
                @click="searchDoctors(dept.id, dept.name)"
              >
                <span>{{ dept.name }}</span>
                <i class="bi bi-chevron-right"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="doctors.length > 0" class="card shadow-sm mb-4" id="doctorsList">
      <div class="card-header bg-light d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Doctors in {{ selectedDeptName }}</h5>
        <button class="btn btn-sm btn-close" @click="doctors = []"></button>
      </div>
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-6 col-xl-4" v-for="doc in doctors" :key="doc.id">
            <div class="card h-100 border-primary">
              <div class="card-body">
                <h5 class="card-title text-primary">{{ doc.name }}</h5>
                <p class="card-text mb-1">{{ doc.specialization }}</p>
                <p class="card-text small text-muted">Fee: ₹{{ doc.consultation_fee }}</p>
                
                <div class="d-grid mt-3">
                  <button 
                    class="btn btn-primary" 
                    :disabled="!doc.is_available"
                    @click="openBookingModal(doc)"
                  >
                    {{ doc.is_available ? 'Book Appointment' : 'Not Available' }}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="bookingModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title">Book Appointment</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitBooking">
              <div class="mb-3">
                <label class="form-label text-muted">Doctor</label>
                <input type="text" class="form-control" :value="selectedDoctor?.name" disabled>
              </div>

              <div class="mb-3">
                <label class="form-label">Date</label>
                <input v-model="bookingForm.date" type="date" class="form-control" required :min="todayDate">
              </div>

              <div class="mb-3">
                <label class="form-label">Time</label>
                <input v-model="bookingForm.time" type="time" class="form-control" required>
              </div>

              <div class="mb-3">
                <label class="form-label">Reason (Optional)</label>
                <textarea v-model="bookingForm.reason" class="form-control" rows="2"></textarea>
              </div>

              <div class="d-grid">
                <button type="submit" class="btn btn-success">Confirm Booking</button>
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
            <h5 class="modal-title">My Medical History</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="table-responsive">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>Date</th>
                    <th>Doctor</th>
                    <th>Diagnosis</th>
                    <th>Prescription</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="record in history" :key="record.id">
                    <td>{{ record.date }}</td>
                    <td>{{ record.doctor }}</td>
                    <td>{{ record.diagnosis || '-' }}</td>
                    <td>{{ record.prescription || '-' }}</td>
                  </tr>
                  <tr v-if="history.length === 0">
                    <td colspan="4" class="text-center text-muted">No medical history found.</td>
                  </tr>
                </tbody>
              </table>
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
  name: 'PatientDashboard',
  data() {
    return {
      departments: [],
      appointments: [],
      doctors: [],
      history: [],
      selectedDeptName: '',
      selectedDoctor: null,
      
      bookingForm: {
        date: '',
        time: '',
        reason: ''
      }
    }
  },
  computed: {
    todayDate() {
      return new Date().toISOString().split('T')[0];
    }
  },
  methods: {
    // 1. Load Dashboard
    async fetchDashboard() {
      try {
        const res = await axios.get('http://127.0.0.1:5000/api/patient/dashboard', {
          headers: { Authorization: this.$store.state.token }
        });
        this.departments = res.data.departments;
        this.appointments = res.data.appointments;
      } catch (err) {
        console.error("Dashboard Error", err);
      }
    },

    // 2. Search Doctors
    async searchDoctors(deptId, deptName) {
      this.selectedDeptName = deptName;
      try {
        const res = await axios.get(`http://127.0.0.1:5000/api/patient/doctors/search?department_id=${deptId}`, {
          headers: { Authorization: this.$store.state.token }
        });
        this.doctors = res.data;
        
        // Scroll to doctors list
        this.$nextTick(() => {
          document.getElementById('doctorsList')?.scrollIntoView({ behavior: 'smooth' });
        });
      } catch (err) { console.error(err); }
    },

    // 3. Booking Logic
    openBookingModal(doctor) {
      this.selectedDoctor = doctor;
      this.bookingForm = { date: '', time: '', reason: '' };
      const modal = new Modal(document.getElementById('bookingModal'));
      modal.show();
    },

    async submitBooking() {
      // Convert Date + Time to ISO String for backend
      const isoDateTime = `${this.bookingForm.date}T${this.bookingForm.time}:00`;
      
      try {
        await axios.post('http://127.0.0.1:5000/api/patient/appointment', {
          doctor_id: this.selectedDoctor.id,
          appointment_datetime: isoDateTime,
          reason: this.bookingForm.reason
        }, {
          headers: { Authorization: this.$store.state.token }
        });

        alert("Appointment Booked Successfully!");
        
        // Hide Modal
        const modalElement = document.getElementById('bookingModal');
        const modalInstance = Modal.getInstance(modalElement);
        modalInstance.hide();
        
        this.doctors = []; // Clear selection
        this.fetchDashboard(); // Refresh list

      } catch (err) {
        alert(err.response?.data?.msg || "Booking Failed");
      }
    },

    // 4. Cancel Logic
    async cancelAppointment(id) {
      if(!confirm("Are you sure you want to cancel?")) return;
      try {
        await axios.put(`http://127.0.0.1:5000/api/patient/appointment/${id}/cancel`, {}, {
          headers: { Authorization: this.$store.state.token }
        });
        this.fetchDashboard();
      } catch (err) { alert("Cancellation Failed"); }
    },

    // 5. History Logic
    async fetchHistory() {
      try {
        const res = await axios.get('http://127.0.0.1:5000/api/patient/history', {
          headers: { Authorization: this.$store.state.token }
        });
        this.history = res.data;
      } catch (err) { console.error("History Error", err); }
    },

    // Helper
    getStatusBadge(status) {
      return {
        'booked': 'bg-primary',
        'completed': 'bg-success',
        'cancelled': 'bg-danger',
        'in_progress': 'bg-warning text-dark'
      }[status] || 'bg-secondary';
    }
  },
  mounted() {
    this.fetchDashboard();
  }
}
</script>