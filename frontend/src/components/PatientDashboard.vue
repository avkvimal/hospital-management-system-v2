<template>
  <div class="container-fluid py-4">
    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="text-primary">
        <i class="bi bi-person-heart"></i> Welcome <span class="fw-bold">{{ $store.state.name || 'Patient' }}</span>
      </h2>
      <div class="d-flex gap-2">
        <button class="btn btn-outline-secondary" data-bs-toggle="modal" data-bs-target="#profileModal">
          <i class="bi bi-pencil-square"></i> Edit Profile
        </button>
        <button class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#historyModal">
          <i class="bi bi-journal-medical"></i> Medical History
        </button>
      </div>
    </div>

    <!-- Upcoming Appointments Card -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card shadow-sm">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-primary">Upcoming Appointments</h5>
          </div>
          <div class="card-body">
            <div v-if="appointments.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-calendar-x display-4"></i>
              <p class="mt-2">No upcoming appointments.</p>
            </div>
            <div v-else class="list-group list-group-flush">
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
                  <span class="badge mb-2 d-block" :class="getStatusBadge(appt.status)">
                    {{ capitalize(appt.status) }}
                  </span>
                  <button v-if="appt.status === 'booked'" class="btn btn-sm btn-outline-danger" @click="cancelAppointment(appt.id)">
                    <i class="bi bi-x-circle"></i> Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Departments & Book Section -->
    <div class="row mb-4">
      <div class="col-lg-4 mb-3">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-primary">Departments</h5>
          </div>
          <div class="card-body">
            <ul class="list-group list-group-flush">
              <li v-for="dept in departments" :key="dept.id" class="list-group-item d-flex justify-content-between align-items-center">
                <span>{{ dept.name }}</span>
                <button class="btn btn-sm btn-outline-primary" @click="searchDoctorsByDept(dept.id)">
                  <i class="bi bi-search"></i> View Doctors
                </button>
              </li>
            </ul>
          </div>
        </div>
      </div>
      <div class="col-lg-8 mb-3">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white d-flex justify-content-between align-items-center">
            <h5 class="mb-0 text-primary">Search Doctors</h5>
            <div class="input-group input-group-sm">
              <input v-model="searchQuery" type="text" class="form-control" placeholder="Search by name or specialization...">
              <button class="btn btn-outline-secondary" @click="searchDoctors">
                <i class="bi bi-search"></i>
              </button>
            </div>
          </div>
          <div class="card-body">
            <div v-if="doctors.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-person-lines-fill display-4"></i>
              <p class="mt-2">No doctors found. Try searching!</p>
            </div>
            <div v-else class="row">
              <div v-for="doctor in doctors" :key="doctor.id" class="col-md-6 mb-3">
                <div class="card h-100">
                  <div class="card-body">
                    <h6 class="card-title text-primary">{{ doctor.name }}</h6>
                    <p class="card-text">{{ doctor.specialization }}</p>
                    <p class="text-muted small">Fee: ₹{{ doctor.consultation_fee }} | Slots: {{ doctor.total_available_slots }}</p>
                    <div class="d-flex gap-2">
                        <button class="btn btn-sm btn-outline-info" @click="showDoctorDetails(doctor)">
                          <i class="bi bi-info-circle"></i> Details
                        </button>
                        <button class="btn btn-sm btn-success" @click="selectDoctor(doctor.id)">
                          <i class="bi bi-calendar-check"></i> Check Availability
                        </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <!-- Booking Modal -->
    <div class="modal fade" id="bookingModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Book Appointment</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitBooking">
              <div class="mb-3">
                <label class="form-label">Doctor</label>
                <input v-model="selectedDoctor.name" class="form-control" readonly>
              </div>
              <div class="row mb-3">
                <div class="col-md-6">
                  <label class="form-label">Date</label>
                  <select v-model="bookingForm.date" class="form-select" required @change="fetchAvailability">
                    <option value="">Select Date</option>
                    <option v-for="(day, date) in availabilityData" :key="date" :value="date">
                      {{ day.day_name }} ({{ date }})
                    </option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label">Time</label>
                  <select v-model="bookingForm.time" class="form-select" required>
                    <option value="">Select Time</option>
                    <option v-for="slot in availableSlots" :key="slot" :value="slot">
                      {{ slot }}
                    </option>
                  </select>
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label">Reason</label>
                <textarea v-model="bookingForm.reason" class="form-control" rows="3" placeholder="Brief description of your concern..."></textarea>
              </div>
              <button type="submit" class="btn btn-success" :disabled="!bookingForm.date || !bookingForm.time">
                Book Appointment
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Profile Edit Modal -->
    <div class="modal fade" id="profileModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Edit Profile</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="updateProfile">
              <div class="mb-3">
                <label class="form-label">Full Name</label>
                <input v-model="profileForm.name" type="text" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="profileForm.email" type="email" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Mobile</label>
                <input v-model="profileForm.mobile" type="tel" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Address</label>
                <textarea v-model="profileForm.address" class="form-control" rows="2"></textarea>
              </div>
              <div class="mb-3">
                <label class="form-label">Pin Code</label>
                <input v-model="profileForm.pin_code" type="text" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Blood Group</label>
                <select v-model="profileForm.blood_group" class="form-select">
                  <option value="">Select Blood Group</option>
                  <option value="A+">A+</option>
                  <option value="A-">A-</option>
                  <option value="B+">B+</option>
                  <option value="B-">B-</option>
                  <option value="AB+">AB+</option>
                  <option value="AB-">AB-</option>
                  <option value="O+">O+</option>
                  <option value="O-">O-</option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label">Emergency Contact</label>
                <input v-model="profileForm.emergency_contact" type="tel" class="form-control">
              </div>
              <button type="submit" class="btn btn-primary">Update Profile</button>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- History Modal -->
    <div class="modal fade" id="historyModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Medical History</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div v-if="history.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-journal-x display-4"></i>
              <p>No history available yet.</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover">
                <thead class="table-light">
                  <tr>
                    <th>Date</th>
                    <th>Doctor</th>
                    <th>Status</th>
                    <th>Diagnosis</th>
                    <th>Prescription</th>
                    <th>Notes</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in history" :key="item.id">
                    <td>{{ item.date }} {{ item.time }}</td>
                    <td>{{ item.doctor }}</td>
                    <td><span class="badge" :class="getStatusBadge(item.status)">{{ capitalize(item.status) }}</span></td>
                    <td>{{ item.diagnosis }}</td>
                    <td>{{ item.prescription }}</td>
                    <td><small>{{ item.notes }}</small></td>
                  </tr>
                </tbody>
              </table>
              <button class="btn btn-outline-secondary" @click="exportHistory">
                <i class="bi bi-download"></i> Export as CSV
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Doctor Details Modal -->
    <div class="modal fade" id="doctorDetailsModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header border-0">
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body text-center py-4">
            <!-- Doctor Avatar -->
            <div class="mb-3">
              <i class="bi bi-person-circle" style="font-size: 80px; color: #6c757d;"></i>
            </div>

            <!-- Doctor Info -->
            <h4 class="fw-bold mb-1">{{ selectedDoctorDetails.name }}</h4>
            <p class="text-muted mb-1">MBBS, DM - {{ selectedDoctorDetails.specialization }}</p>
            <p class="text-muted mb-3">Medical {{ selectedDoctorDetails.specialization }}ist</p>
            
            <!-- Experience -->
            <p class="mb-1">
              <strong>{{ selectedDoctorDetails.experience_years || 8 }} Years Experience Overall</strong>
            </p>
            <p class="text-muted small">
              ({{ (selectedDoctorDetails.experience_years || 8) - 3 }} years as specialist)
            </p>

            <!-- Bio -->
            <div class="text-start mt-4 px-3">
              <p class="text-muted">
                Dr. {{ selectedDoctorDetails.name?.split(' ').pop() || 'mnop' }} is a Medical 
                {{ selectedDoctorDetails.specialization }}ist in India and has an experience of 
                {{ selectedDoctorDetails.experience_years || 20 }} years in this field.
              </p>
            </div>

            <!-- Action Buttons -->
            <div class="d-flex gap-2 justify-content-center mt-4">
              <button class="btn btn-outline-primary" @click="viewAvailabilityFromDetails" data-bs-dismiss="modal">
                check availability
              </button>
              <button class="btn btn-outline-secondary" data-bs-dismiss="modal">
                Go Back
              </button>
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
  name: 'PatientDashboard',
  data() {
    return {
      departments: [],
      appointments: [],
      doctors: [],
      history: [],
      searchQuery: '',
      selectedDoctor: { id: null, name: '' },
      availabilityData: {},
      availableSlots: [],
      bookingForm: { date: '', time: '', reason: '' },
      profileForm: {
        name: '',
        email: '',
        mobile: '',
        address: '',
        pin_code: '',
        blood_group: '',
        emergency_contact: ''
      },
      selectedDoctorDetails: {
        id: null,
        name: '',
        specialization: '',
        experience_years: 0,
        consultation_fee: 0
      }
    };
  },
  methods: {
    // 1. Fetch Dashboard Data
    async fetchDashboard() {
      try {
        const res = await this.$axios.get('/api/patient/dashboard');
        this.departments = res.data.departments;
        this.appointments = res.data.appointments;
      } catch (err) {
        console.error('Dashboard fetch error:', err);
        alert('Failed to load dashboard');
      }
    },

    // 2. Search Doctors
    async searchDoctors() {
      try {
        const params = { q: this.searchQuery };
        if (this.selectedDeptId) params.department_id = this.selectedDeptId;
        const res = await this.$axios.get('/api/patient/doctors/search', { params });
        this.doctors = res.data;
      } catch (err) {
        console.error('Search error:', err);
        alert('Search failed');
      }
    },

    // 3. Search by Department
    searchDoctorsByDept(deptId) {
      this.selectedDeptId = deptId;
      this.searchQuery = '';
      this.doctors = []; // Clear previous
      this.searchDoctors(); // Trigger search
    },

    // 4. Select Doctor & Fetch Availability
    async selectDoctor(doctorId) {
      this.selectedDoctor.id = doctorId;
      
      try {
        const res = await this.$axios.get(`/api/patient/doctor/${doctorId}/availability`);
        
        // Validate response structure
        if (!res.data || !res.data.availability) {
          throw new Error('Invalid response format from server');
        }
        
        this.selectedDoctor.name = res.data.doctor_name || 'Unknown Doctor';
        this.availabilityData = res.data.availability;
        this.bookingForm.date = '';
        this.availableSlots = [];

        // Check if doctor has ANY available slots across all 7 days
        const hasAnySlots = Object.values(this.availabilityData).some(
          dayData => Array.isArray(dayData.slots) && dayData.slots.length > 0
        );
        
        if (!hasAnySlots) {
          alert('No Available Slots\n\nThis doctor has no available time slots in the next 7 days.\n\nPlease try:\n• Another doctor\n• Contact the hospital directly');
          return; // Don't open the modal
        }

        // Show booking modal
        const modalEl = document.getElementById('bookingModal');
        if (!modalEl) {
          console.error('Booking modal element not found');
          alert('System error: Booking form not available');
          return;
        }
        
        const modal = Modal.getOrCreateInstance(modalEl);
        modal.show();
        
      } catch (err) {
        console.error('Availability fetch error:', err);
        
        // Detailed error messages based on error type
        let errorMsg = 'Failed to load doctor availability.\n\n';
        
        if (err.response) {
          // Server responded with error
          const status = err.response.status;
          const data = err.response.data;
          
          if (status === 404) {
            errorMsg += 'Doctor not found. They may have been removed from the system.';
          } else if (status === 500) {
            errorMsg += (data.msg || data.error || 'Server error. Please contact support.');
          } else if (status === 401 || status === 403) {
            errorMsg += 'Session expired. Please log in again.';
            // Optionally redirect to login
            // this.$router.push('/login');
          } else {
            errorMsg += (data.msg || data.error || 'Unknown error occurred.');
          }
        } else if (err.request) {
          // Request made but no response
          errorMsg += 'Cannot connect to server. Please check your internet connection.';
        } else {
          // Other errors
          errorMsg += (err.message || 'An unexpected error occurred.');
        }
        
        alert(errorMsg);
      }
    },


    // 6. Submit Booking
    async submitBooking() {
      if (!this.bookingForm.date || !this.bookingForm.time) return;
      
      // Extract Start Time from Range
      // The value is "16:00 - 21:00", we need just "16:00"
      let timePart = this.bookingForm.time;
      if (timePart.includes('-')) {
        timePart = timePart.split('-')[0].trim(); 
      }

      const isoDateTime = `${this.bookingForm.date}T${timePart}:00`;
      
      try {
        await this.$axios.post('/api/patient/appointment', {
          doctor_id: this.selectedDoctor.id,
          appointment_datetime: isoDateTime,
          reason: this.bookingForm.reason
        });
        
        alert('Appointment booked successfully!');
        this.fetchDashboard(); // Refresh UI
        
        // Hide modal
        const modal = Modal.getInstance(document.getElementById('bookingModal'));
        modal.hide();
        this.resetBookingForm();
        
      } catch (err) {
        console.error(err);
        alert(err.response?.data?.msg || 'Booking failed');
      }
    },

    // 7. Cancel Appointment
    async cancelAppointment(id) {
      if (!confirm('Are you sure you want to cancel?')) return;
      try {
        await this.$axios.put(`/api/patient/appointment/${id}/cancel`, {});
        this.fetchDashboard();
        alert('Appointment cancelled');
      } catch (err) {
        alert('Cancellation failed');
      }
    },

    fetchAvailability() {
      if (!this.bookingForm.date) {
        this.availableSlots = [];
        this.bookingForm.time = '';
        return;
      }

      const day = this.availabilityData[this.bookingForm.date];
      this.availableSlots = (day && Array.isArray(day.slots)) ? day.slots : [];
      this.bookingForm.time = '';

      if (this.availableSlots.length === 0) {
        console.warn('No slots available on selected date.');
      }
    },

    // 8. Fetch & Show History
    async fetchHistory() {
      try {
        const res = await this.$axios.get('/api/patient/history');
        this.history = res.data;
      } catch (err) {
        console.error('History error:', err);
        alert('Failed to load history');
      }
    },


    // 9. Export History (Client-Side CSV)
    exportHistory() {
      try {
        if (this.history.length === 0) {
          alert('No history data to export');
          return;
        }

        // Create CSV content
        let csv = 'Date,Time,Doctor,Status,Diagnosis,Prescription,Notes\n';
        
        this.history.forEach(item => {
          // Escape quotes in data
          const escape = (str) => `"${String(str || '-').replace(/"/g, '""')}"`;
          
          csv += `${escape(item.date)},${escape(item.time)},${escape(item.doctor)},${escape(item.status)},${escape(item.diagnosis)},${escape(item.prescription)},${escape(item.notes)}\n`;
        });

        // Create and download file
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `medical_history_${new Date().toISOString().split('T')[0]}.csv`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);

        alert('Medical history exported successfully!');
      } catch (err) {
        console.error('Export error:', err);
        alert('Export failed: ' + (err.message || 'Unknown error'));
      }
    },


    // 10. Update Profile
    async updateProfile() {
      try {
        await this.$axios.put('/api/patient/profile', this.profileForm);
        alert('Profile updated!');
        this.$store.commit('auth_success', { ...this.$store.state, name: this.profileForm.name }); // Update store
        // Hide modal
        const modal = Modal.getInstance(document.getElementById('profileModal'));
        modal.hide();
      } catch (err) {
        alert('Update failed');
      }
    },

    async fetchProfile() {
  try {
    const res = await this.$axios.get('/api/patient/profile');
  this.profileForm = res.data;
   } catch (err) {
   // fallback (populate at least name/email from store if API fails)
   this.profileForm = {
     name: this.$store.state.name || '',
     email: this.$store.state.username || '',
     mobile: '',
      address: '',
      pin_code: '',
      blood_group: '',
      emergency_contact: ''
    };
  }
},


    // Show Doctor Details Modal
    showDoctorDetails(doctor) {
      this.selectedDoctorDetails = {
        id: doctor.id,
        name: doctor.name,
        specialization: doctor.specialization,
        experience_years: doctor.experience_years || 8,
        consultation_fee: doctor.consultation_fee
      };
      
      const modal = new Modal(document.getElementById('doctorDetailsModal'));
      modal.show();
    },

    // View availability from details modal
    viewAvailabilityFromDetails() {
      this.selectDoctor(this.selectedDoctorDetails.id);
    },

    // Helpers
    getStatusBadge(status) {
      return {
        'booked': 'bg-primary',
        'completed': 'bg-success',
        'cancelled': 'bg-danger',
        'in_progress': 'bg-warning text-dark'
      }[status] || 'bg-secondary';
    },
    capitalize(str) {
      return str.charAt(0).toUpperCase() + str.slice(1);
    },
    resetBookingForm() {
      this.bookingForm = { date: '', time: '', reason: '' };
      this.selectedDoctor = { id: null, name: '' };
      this.availabilityData = {};
      this.availableSlots = [];
    },
    openBookingModal() {
      // Fallback: Open with first doctor or prompt search
      if (this.doctors.length === 0) {
        this.searchDoctors(); // Ensure list loaded
      }
      if (this.doctors.length > 0) {
        this.selectDoctor(this.doctors[0].id);
      }
    }
  },

  async mounted() {
    // Load Profile from backend
    await this.fetchDashboard();

    // Refresh profile when opening the profile modal
    document.getElementById('profileModal').addEventListener('shown.bs.modal', async () => {
        await this.fetchProfile();
      });

    // Listen for history modal open
    document.getElementById('historyModal').addEventListener('shown.bs.modal', () => {
      if (this.history.length === 0) this.fetchHistory();
    });
  }
};
</script>

<style scoped>
.card { transition: box-shadow 0.3s; }
.card:hover { box-shadow: 0 0.5rem 1rem rgba(0,0,0,0.15); }
.badge { font-size: 0.75rem; }
</style>