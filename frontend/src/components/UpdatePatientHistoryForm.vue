<template>
  <div class="modal fade" id="updatePatientHistoryModal" tabindex="-1" ref="modalRef">
    <div class="modal-dialog modal-lg modal-dialog-centered">
      <div class="modal-content border-0 shadow-lg">
        <div class="modal-header bg-primary text-white border-0">
          <div>
            <h5 class="modal-title fw-bold">
              <i class="bi bi-pen-fill me-2"></i>Update Patient History
            </h5>
            <p class="mb-0 small opacity-75">
              Patient Name: {{ patientName }}<br>
              Department: {{ department }}
            </p>
          </div>
          <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
        </div>

        <div class="modal-body p-4">
          <form @submit.prevent="saveHistory">
            <div class="row g-3 mb-3">
              <!-- Visit Type -->
              <div class="col-md-6">
                <label class="form-label fw-bold">Visit Type</label>
                <input 
                  v-model="form.visit_type" 
                  type="text" 
                  class="form-control" 
                  placeholder="e.g., In-person, Online"
                >
              </div>

              <!-- Test Done -->
              <div class="col-md-6">
                <label class="form-label fw-bold">Test Done</label>
                <input 
                  v-model="form.tests_done" 
                  type="text" 
                  class="form-control" 
                  placeholder="e.g., ECG, Blood Test"
                >
              </div>
            </div>

            <!-- Diagnosis -->
            <div class="mb-3">
              <label class="form-label fw-bold">
                <i class="bi bi-heart-pulse me-2 text-danger"></i>Diagnosis
              </label>
              <textarea 
                v-model="form.diagnosis" 
                class="form-control" 
                rows="3" 
                placeholder="Enter diagnosis details..."
              ></textarea>
            </div>

            <!-- Medicines Section -->
            <div class="mb-3">
              <label class="form-label fw-bold">
                <i class="bi bi-capsule me-2 text-primary"></i>Medicines
              </label>
              <div class="border rounded p-3 bg-light">
                <div v-for="(med, index) in medicines" :key="index" class="d-flex gap-2 mb-2 align-items-center">
                  <span class="fw-semibold">Medicine {{ index + 1 }}</span>
                  <input 
                    v-model="med.name"
                    type="text" 
                    class="form-control form-control-sm flex-grow-1" 
                    placeholder="Medicine name"
                  >
                  <input 
                    v-model="med.dosage"
                    type="text" 
                    class="form-control form-control-sm" 
                    style="width: 80px;"
                    placeholder="1-0-1"
                  >
                  <button 
                    type="button" 
                    class="btn btn-sm btn-outline-danger"
                    @click="removeMedicine(index)"
                    v-if="medicines.length > 1"
                  >
                    <i class="bi bi-x-lg"></i>
                  </button>
                </div>
                <button 
                  type="button" 
                  class="btn btn-sm btn-outline-primary mt-2"
                  @click="addMedicine"
                >
                  <i class="bi bi-plus-circle me-1"></i>Add Medicine
                </button>
              </div>
              <small class="text-muted">
                Students can add/remove fields based on what they want to show as patient's history
              </small>
            </div>

            <!-- Prescription -->
            <div class="mb-3">
              <label class="form-label fw-bold">
                <i class="bi bi-clipboard2-pulse me-2 text-success"></i>Prescription
              </label>
              <textarea 
                v-model="form.prescription" 
                class="form-control" 
                rows="3" 
                placeholder="Enter prescription and instructions..."
              ></textarea>
            </div>
          </form>
        </div>

        <div class="modal-footer border-0 bg-light">
          <button type="button" class="btn btn-outline-secondary px-4" data-bs-dismiss="modal">
            <i class="bi bi-x-lg me-2"></i>Cancel
          </button>
          <button type="button" class="btn btn-primary px-5 shadow-sm" @click="saveHistory">
            <i class="bi bi-check-circle me-2"></i>Save
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap';

export default {
  name: 'UpdatePatientHistoryForm',
  
  data() {
    return {
      modalInstance: null,
      patientId: null,
      patientName: '',
      department: '',
      form: {
        visit_type: '',
        tests_done: '',
        diagnosis: '',
        prescription: ''
      },
      medicines: [
        { name: '', dosage: '' }
      ]
    };
  },

  mounted() {
    this.modalInstance = new Modal(this.$refs.modalRef);
  },

  methods: {
    open(appointmentData) {
      this.patientId = appointmentData.patient_id;
      this.patientName = appointmentData.patient_name;
      this.department = appointmentData.department || 'Cardiology';
      
      // Reset form
      this.form = {
        visit_type: '',
        tests_done: '',
        diagnosis: '',
        prescription: ''
      };
      this.medicines = [{ name: '', dosage: '' }];
      
      this.modalInstance.show();
    },

    addMedicine() {
      this.medicines.push({ name: '', dosage: '' });
    },

    removeMedicine(index) {
      this.medicines.splice(index, 1);
    },

    async saveHistory() {
      try {
        // Format medicines as string
        const medicinesStr = this.medicines
          .filter(m => m.name)
          .map(m => `${m.name} ${m.dosage}`)
          .join(', ');

        await this.$axios.post(`/api/doctor/patient/${this.patientId}/history`, {
          visit_type: this.form.visit_type,
          tests_done: this.form.tests_done,
          diagnosis: this.form.diagnosis,
          prescription: this.form.prescription,
          medicines: medicinesStr
        });

        this.modalInstance.hide();
        this.$emit('history-updated');
        alert('Patient history updated successfully!');
      } catch (err) {
        console.error(err);
        alert('Failed to update patient history.');
      }
    }
  }
};
</script>
