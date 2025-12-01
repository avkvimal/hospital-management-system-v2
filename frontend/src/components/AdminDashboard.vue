<template>
  <div>
    <!-- Tab Navigation -->
    <ul class="nav nav-tabs mb-4">
      <li class="nav-item">
        <button 
          class="nav-link" 
          :class="{ active: activeTab === 'dashboard' }" 
          @click="activeTab = 'dashboard'"
        >
          <i class="bi bi-speedometer2"></i> Dashboard
        </button>
      </li>
      <li class="nav-item">
        <button 
          class="nav-link" 
          :class="{ active: activeTab === 'history' }" 
          @click="activeTab = 'history'"
        >
          <i class="bi bi-clock-history"></i> History
        </button>
      </li>
      <li class="nav-item">
        <button 
          class="nav-link" 
          :class="{ active: activeTab === 'analytics' }" 
          @click="activeTab = 'analytics'"
        >
          <i class="bi bi-graph-up"></i> Analytics
        </button>
      </li>
    </ul>

    <!-- Tab Content: Dashboard -->
    <div v-show="activeTab === 'dashboard'">
      <div class="container-fluid py-4 bg-light">
        <!-- Header -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card border-0 shadow-sm bg-black text-white">
              <div class="card-body d-flex justify-content-between align-items-center flex-wrap">
                <div>
                  <h2 class="mb-1">
                    <i class="bi bi-person-circle me-2"></i>
                    Welcome <span class="fw-bold">{{ $store.state.name || 'Admin' }}</span>
                  </h2>
                  <p class="mb-0 opacity-75">Monitor hospital activity and manage users</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Stats Cards -->
        <div class="row mb-4 g-3">
          <div class="col-md-4">
            <div class="card text-white bg-primary shadow-sm border-0 h-100">
              <div class="card-body">
                <h5 class="card-title mb-3">
                  <i class="bi bi-people-fill me-2"></i>Total Doctors
                </h5>
                <p class="card-text fs-1 fw-bold">{{ stats.total_doctors }}</p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card text-white bg-success shadow-sm border-0 h-100">
              <div class="card-body">
                <h5 class="card-title mb-3">
                  <i class="bi bi-person-wheelchair me-2"></i>Total Patients
                </h5>
                <p class="card-text fs-1 fw-bold">{{ stats.total_patients }}</p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card text-dark bg-warning shadow-sm border-0 h-100">
              <div class="card-body">
                <h5 class="card-title mb-3">
                  <i class="bi bi-calendar-check me-2"></i>Upcomming Appointments
                </h5>
                <p class="card-text fs-1 fw-bold">{{ stats.total_appointments }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Upcoming Appointments -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card shadow-sm border-0">
              <div class="card-header bg-white border-bottom d-flex justify-content-between align-items-center">
                <h5 class="mb-0 text-primary fw-bold">
                  <i class="bi bi-calendar-event me-2"></i>Upcoming Appointments
                </h5>
                <span class="badge bg-primary rounded-pill">
                  {{ upcomingAppointments.length }} Scheduled
                </span>
              </div>
              <div class="card-body">
                <div class="table-responsive">
                  <table class="table table-hover align-middle mb-0">
                    <thead class="table-light">
                      <tr>
                        <th>ID</th>
                        <th>Patient Name</th>
                        <th>Doctor Name</th>
                        <th>Department</th>
                        <th>Date</th>
                        <th>Status</th>
                        <th>Patient History</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="appt in upcomingAppointments" :key="appt.appointment_id">
                        <td>{{ appt.appointment_code }}</td>
                        <td>{{ appt.patient_name }}</td>
                        <td>{{ appt.doctor_name }}</td>
                        <td>
                          <span class="badge bg-info text-dark">{{ appt.department }}</span>
                        </td>
                        <td>{{ appt.date }}</td>
                        <td>
                          <span class="badge bg-warning text-dark text-uppercase">
                            {{ appt.status }}
                          </span>
                        </td>
                        <td>
                          <button
                            class="btn btn-sm btn-outline-primary"
                            @click="openHistory(appt.patient_id, appt.patient_name)"
                          >
                            <i class="bi bi-eye me-1"></i>View
                          </button>
                        </td>
                      </tr>
                      <tr v-if="upcomingAppointments.length === 0">
                        <td colspan="7" class="text-center text-muted py-4">
                          No upcoming appointments found.
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Manage Doctors -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card shadow-sm border-0">
              <div class="card-header bg-white d-flex justify-content-between align-items-center">
                <h5 class="mb-0 text-primary fw-bold">
                  <i class="bi bi-person-badge me-2"></i>Manage Doctors
                </h5>
                <button
                  class="btn btn-sm btn-primary"
                  data-bs-toggle="modal"
                  data-bs-target="#addDoctorModal"
                  title="Register a new doctor"
                >
                  <i class="bi bi-plus-circle me-1"></i>Add New
                </button>
              </div>
              <div class="card-body">
                <div class="input-group mb-3">
                  <span class="input-group-text">
                    <i class="bi bi-search"></i>
                  </span>
                  <input
                    v-model="docSearch"
                    @input="searchDoctors"
                    type="text"
                    class="form-control"
                    placeholder="Search Doctor Name..."
                  >
                </div>
                
                <div class="table-responsive">
                  <table class="table table-hover align-middle mb-0">
                    <thead class="table-light">
                      <tr>
                        <th>Name</th>
                        <th>Specialization</th>
                        <th>Status</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="doc in doctors"
                        :key="doc.id"
                        :class="{ 'table-secondary': doc.is_blacklisted }"
                      >
                        <td>
                          <strong>{{ doc.name }}</strong><br>
                          <small class="text-muted">
                            {{ doc.code }} | {{ doc.mobile }}
                          </small>
                        </td>
                        <td>{{ doc.specialization }}</td>
                        <td>
                          <span
                            v-if="doc.is_blacklisted"
                            class="badge bg-dark"
                          >Blocked</span>
                          <span
                            v-else
                            class="badge bg-success"
                          >Active</span>
                        </td>
                        <td>
                          <button
                            class="btn btn-sm btn-warning me-2"
                            @click="openEditModal(doc, 'doctor')"
                            title="Edit Details"
                          >
                            <i class="bi bi-pencil-square"></i>
                          </button>
                          <button
                            class="btn btn-sm me-2"
                            :class="doc.is_blacklisted ? 'btn-secondary' : 'btn-dark'"
                            @click="toggleBlacklist(doc.user_id, 'doctor')"
                            :title="doc.is_blacklisted ? 'Unblock User' : 'Block User'"
                          >
                            <i class="bi bi-slash-circle"></i>
                          </button>
                          <button
                            class="btn btn-sm btn-outline-danger"
                            @click="removeDoctor(doc.id)"
                            title="Delete Permanently"
                          >
                            <i class="bi bi-trash"></i>
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Manage Patients -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card shadow-sm border-0">
              <div class="card-header bg-white d-flex justify-content-between align-items-center">
                <h5 class="mb-0 text-success fw-bold">
                  <i class="bi bi-people me-2"></i>Manage Patients
                </h5>
              </div>
              <div class="card-body">
                <div class="input-group mb-3">
                  <span class="input-group-text">
                    <i class="bi bi-search"></i>
                  </span>
                  <input
                    v-model="patientSearch"
                    @input="searchPatients"
                    type="text"
                    class="form-control"
                    placeholder="Search Patient Name..."
                  >
                </div>

                <div class="table-responsive">
                  <table class="table table-hover align-middle mb-0">
                    <thead class="table-light">
                      <tr>
                        <th>Name</th>
                        <th>Contact</th>
                        <th>Status</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr
                        v-for="pat in patients"
                        :key="pat.id"
                        :class="{ 'table-secondary': pat.is_blacklisted }"
                      >
                        <td>{{ pat.name }}</td>
                        <td>
                          <small class="d-block">{{ pat.email }}</small>
                          <small class="text-muted">{{ pat.mobile }}</small>
                        </td>
                        <td>
                          <span
                            v-if="pat.is_blacklisted"
                            class="badge bg-dark"
                          >Blocked</span>
                          <span
                            v-else
                            class="badge bg-success"
                          >Active</span>
                        </td>
                        <td>
                          <button
                            class="btn btn-sm btn-warning me-2"
                            @click="openEditModal(pat, 'patient')"
                            title="Edit Details"
                          >
                            <i class="bi bi-pencil-square"></i>
                          </button>
                          <button
                            class="btn btn-sm me-2"
                            :class="pat.is_blacklisted ? 'btn-secondary' : 'btn-dark'"
                            @click="toggleBlacklist(pat.user_id, 'patient')"
                            :title="pat.is_blacklisted ? 'Unblock User' : 'Block User'"
                          >
                            <i class="bi bi-slash-circle"></i>
                          </button>
                          <button
                            class="btn btn-sm btn-outline-danger"
                            @click="removePatient(pat.id)"
                            title="Delete Permanently"
                          >
                            <i class="bi bi-trash"></i>
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div> <!-- /container -->
    </div>

    <!-- Tab Content: History -->
    <div v-show="activeTab === 'history'">
      <AdminHistory />
    </div>

    <!-- Tab Content: Analytics -->
    <div v-show="activeTab === 'analytics'">
      <AdminAnalytics />
    </div>

    <!-- Register Doctor Modal -->
    <div class="modal fade" id="addDoctorModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title">Register New Doctor</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitNewDoctor">
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Username</label>
                  <input v-model="newDoc.username" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Password</label>
                  <input v-model="newDoc.password" type="password" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Full Name</label>
                  <input v-model="newDoc.name" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Email</label>
                  <input v-model="newDoc.email" type="email" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Mobile</label>
                  <input v-model="newDoc.mobile" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Doctor Code</label>
                  <input v-model="newDoc.doctor_code" type="text" class="form-control" required placeholder="e.g. DOC-005">
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Specialization</label>
                  <input v-model="newDoc.specialization" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">
                    Department ID
                    <small class="text-muted">(1=Cardiology, 2=Neurology, etc.)</small>
                  </label>
                  <input
                    v-model.number="newDoc.department_id"
                    type="number"
                    class="form-control"
                    placeholder="e.g. 2"
                    min="1"
                    required
                  >
                </div>
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                <button type="submit" class="btn btn-primary">Register Doctor</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Patient History Modal using shared PatientHistory.vue -->
    <div class="modal fade" id="historyModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-xl modal-dialog-centered modal-dialog-scrollable">
        <div class="modal-content border-0 shadow-lg">
          <div class="modal-header border-bottom-0 pb-0">
            <h3 class="modal-title">Patient History - {{ selectedPatientName }}</h3>
            <button
              type="button"
              class="btn btn-outline-primary px-4 rounded-pill"
              data-bs-dismiss="modal"
            >
              back
            </button>
          </div>
          <div class="modal-body pt-2">
            <PatientHistory
              v-if="selectedPatientId"
              role="admin"
              :patientId="selectedPatientId"
              :showBack="false"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- Edit User Modal -->
    <div class="modal fade" id="editUserModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-warning">
            <h5 class="modal-title">
              Edit {{ editMode === 'doctor' ? 'Doctor' : 'Patient' }}
            </h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitEdit">
              <div class="mb-3">
                <label class="form-label">Full Name</label>
                <input v-model="editData.name" type="text" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="editData.email" type="email" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Mobile</label>
                <input v-model="editData.mobile" type="text" class="form-control" required>
              </div>
              
              <div v-if="editMode === 'doctor'">
                <div class="mb-3">
                  <label class="form-label">Specialization</label>
                  <input v-model="editData.specialization" type="text" class="form-control">
                </div>
                <div class="mb-3">
                  <label class="form-label">Consultation Fee</label>
                  <input v-model="editData.consultation_fee" type="number" class="form-control">
                </div>
              </div>

              <div class="d-grid">
                <button type="submit" class="btn btn-warning">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import { Modal } from 'bootstrap';
import AdminHistory from './AdminHistory.vue';
import AdminAnalytics from './AdminAnalytics.vue';
import PatientHistory from './PatientHistory.vue';

export default {
  name: 'AdminDashboard',
  components: {
    AdminHistory,
    AdminAnalytics,
    PatientHistory
  },
  data() {
    return {
      activeTab: 'dashboard',
      stats: { total_doctors: 0, total_patients: 0, total_appointments: 0 },
      docSearch: '',
      patientSearch: '',
      doctors: [],
      patients: [],
      upcomingAppointments: [],
      selectedPatientName: '',
      selectedPatientId: null,
      newDoc: {
        username: '',
        password: '',
        name: '',
        email: '',
        mobile: '',
        doctor_code: '',
        specialization: '',
        department_id: '',
        consultation_fee: 500
      },
      editMode: '',
      editData: {},
      historyModalInstance: null
    };
  },
  methods: {
    async fetchDashboardData() {
      try {
        const statsRes = await this.$axios.get('/api/admin/dashboard');
        this.stats = statsRes.data;

        const histRes = await this.$axios.get('/api/admin/appointments/history');
        this.upcomingAppointments = histRes.data
          .filter(a => a.status === 'booked')
          .slice(0, 5);
      } catch (err) {
        console.error('Error fetching data', err);
      }
    },

    openHistory(patientId, patientName) {
      this.selectedPatientId = patientId;
      this.selectedPatientName = patientName || 'Patient';
      if (!this.historyModalInstance) {
        this.historyModalInstance = new Modal(document.getElementById('historyModal'));
      }
      this.historyModalInstance.show();
    },

    async searchDoctors() {
      try {
        const query = this.docSearch.trim() === '' ? '' : `?q=${this.docSearch}`;
        const res = await this.$axios.get(`/api/admin/doctors/search${query}`);
        this.doctors = res.data;
      } catch (err) {
        console.error(err);
      }
    },

    async searchPatients() {
      try {
        const query = this.patientSearch.trim() === '' ? '' : `?q=${this.patientSearch}`;
        const res = await this.$axios.get(`/api/admin/patients/search${query}`);
        this.patients = res.data;
      } catch (err) {
        console.error(err);
      }
    },

    async submitNewDoctor() {
      try {
        const payload = {
          username: this.newDoc.username.trim(),
          password: this.newDoc.password,
          name: this.newDoc.name.trim(),
          email: this.newDoc.email.trim(),
          mobile: this.newDoc.mobile.trim(),
          doctor_code: this.newDoc.doctor_code.trim().toUpperCase(),
          specialization: this.newDoc.specialization.trim(),
          department_id: Number(this.newDoc.department_id),
          consultation_fee: 800
        };

        console.log('Sending doctor data:', payload);

        await this.$axios.post('/api/admin/doctor', payload);

        alert('Doctor added successfully!');

        const modal = Modal.getInstance(document.getElementById('addDoctorModal'));
        modal && modal.hide();

        this.newDoc = {
          username: '',
          password: '',
          name: '',
          email: '',
          mobile: '',
          doctor_code: '',
          specialization: '',
          department_id: '',
          consultation_fee: 500
        };

        this.searchDoctors();
        this.fetchDashboardData();
      } catch (err) {
        const msg =
          err.response?.data?.msg || err.response?.data?.error || 'Unknown error';
        alert('Failed to add doctor: ' + msg);
        console.error('Add doctor error:', err.response?.data);
      }
    },

    async removeDoctor(id) {
      if (!confirm('Delete this doctor? This cannot be undone.')) return;
      try {
        await this.$axios.delete(`/api/admin/doctor/${id}`);
        this.searchDoctors();
        this.fetchDashboardData();
      } catch (err) {
        alert('Failed to delete');
      }
    },

    async removePatient(id) {
      if (!confirm('Delete this patient?')) return;
      try {
        await this.$axios.delete(`/api/admin/patient/${id}`);
        this.searchPatients();
        this.fetchDashboardData();
      } catch (err) {
        alert('Failed to delete');
      }
    },

    openEditModal(user, type) {
      this.editMode = type;
      this.editData = { ...user };
      const modal = new Modal(document.getElementById('editUserModal'));
      modal.show();
    },

    async submitEdit() {
      try {
        const url = `/api/admin/${this.editMode}/${this.editData.id}`;
        await this.$axios.put(url, this.editData);
        alert('Updated Successfully!');
        const modal = Modal.getInstance(document.getElementById('editUserModal'));
        modal && modal.hide();

        this.searchDoctors();
        this.searchPatients();
      } catch (err) {
        alert('Update failed');
      }
    },

    async toggleBlacklist(userId, type) {
      try {
        await this.$axios.put(`/api/admin/user/${userId}/blacklist`, {});
        if (type === 'doctor') this.searchDoctors();
        else this.searchPatients();
      } catch (err) {
        alert('Action failed');
      }
    }
  },
  mounted() {
    this.fetchDashboardData();
    this.searchDoctors();
    this.searchPatients();
  }
};
</script>