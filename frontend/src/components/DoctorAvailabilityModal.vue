<template>
  <div class="modal fade" ref="modalRef" tabindex="-1" data-bs-backdrop="static">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content border-0 shadow-lg">
        <div class="modal-header bg-primary text-white">
          <h5 class="modal-title fw-bold">Doctor's Availability</h5>
          <button type="button" class="btn-close btn-close-white" @click="hideModal"></button>
        </div>
        <div class="modal-body p-4">
          
          <div v-if="isLoading" class="text-center py-4">
            <div class="spinner-border text-primary" role="status"></div>
            <p class="mt-2 text-muted">Loading your schedule...</p>
          </div>

          <div v-else>
            <p class="text-secondary fw-bold mb-4 text-center">
              Tap a slot to mark it as <span class="text-success">Available</span>.
            </p>

            <div class="row g-3">
              <div v-for="day in days" :key="day.isoDate" class="col-12">
                <div class="d-flex align-items-center justify-content-between p-3 border rounded shadow-sm bg-light">
                  
                  <div class="fw-bold text-dark" style="width: 100px;">
                    {{ day.displayDate }}
                    <div class="small text-muted" style="font-size: 0.7em">{{ day.dayName }}</div>
                  </div>

                  <button
                    @click="toggleSlot(day, 'morning')"
                    class="btn flex-grow-1 mx-2 transition-btn"
                    :class="day.morning ? 'btn-success' : 'btn-outline-danger'"
                  >
                    <i :class="day.morning ? 'bi bi-check-circle-fill' : 'bi bi-x-circle'" class="me-1"></i>
                    08:00 - 12:00
                  </button>

                  <button
                    @click="toggleSlot(day, 'evening')"
                    class="btn flex-grow-1 mx-2 transition-btn"
                    :class="day.evening ? 'btn-success' : 'btn-outline-danger'"
                  >
                    <i :class="day.evening ? 'bi bi-check-circle-fill' : 'bi bi-x-circle'" class="me-1"></i>
                    16:00 - 21:00
                  </button>
                </div>
              </div>
            </div>

            <div class="text-center mt-4">
              <div class="d-flex justify-content-center gap-3">
                  <span class="badge bg-success">Available</span>
                  <span class="badge bg-danger">Not Available</span>
              </div>
            </div>
          </div>
        </div>

        <div class="modal-footer justify-content-center border-0 pt-0">
          <button @click="saveAvailability" class="btn btn-primary btn-lg px-5 rounded-pill shadow" :disabled="isSaving || isLoading">
            <span v-if="isSaving" class="spinner-border spinner-border-sm me-2"></span>
            {{ isSaving ? 'Saving...' : 'Update Schedule' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import { Modal } from 'bootstrap';

export default {
  name: 'DoctorAvailabilityModal',
  data() {
    return {
      days: [],
      modalInstance: null,
      isSaving: false,
      isLoading: false // New state for loading data
    };
  },
  mounted() {
    this.modalInstance = new Modal(this.$refs.modalRef);
  },
  methods: {
    async open() {
      this.generateDays(); // 1. Generate fresh structure
      this.modalInstance.show();
      await this.fetchAvailability(); // 2. Fetch and fill data from backend
    },
    
    hideModal() {
      this.modalInstance.hide();
    },

    generateDays() {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      
      const newDays = [];
      const dayNames = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

      for (let i = 0; i < 7; i++) {
        const date = new Date(today);
        date.setDate(today.getDate() + i);
        
        const displayDate = date.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit' });
        const isoDate = date.toISOString().split('T')[0];

        newDays.push({
          isoDate: isoDate,
          displayDate: displayDate,
          dayName: dayNames[date.getDay()],
          morning: false, 
          evening: false
        });
      }
      this.days = newDays;
    },

    async fetchAvailability() {
      this.isLoading = true;
      const token = this.$store.state.token;
      
      try {
        // GET request to retrieve saved data
        const response = await axios.get('http://127.0.0.1:5000/api/doctor/availability', {
          headers: { 'Authorization': token }
        });

        const savedData = response.data; // Expecting: [{date: '2023-11-29', slots: ['08:00 - 12:00']}]

        // Map saved data to our UI 'days' array
        if (Array.isArray(savedData)) {
            this.days.forEach(day => {
                const savedDay = savedData.find(d => d.date === day.isoDate);
                if (savedDay && savedDay.slots) {
                    if (savedDay.slots.includes('08:00 - 12:00')) day.morning = true;
                    if (savedDay.slots.includes('16:00 - 21:00')) day.evening = true;
                }
            });
        }
      } catch (err) {
        console.error("Failed to load availability:", err);
        // We don't alert here to avoid annoying the user if it's just empty
      } finally {
        this.isLoading = false;
      }
    },

    toggleSlot(day, period) {
      if (period === 'morning') day.morning = !day.morning;
      if (period === 'evening') day.evening = !day.evening;
    },

    async saveAvailability() {
      this.isSaving = true;
      const token = this.$store.state.token; 
      
      if (!token) {
        alert("Authentication Error: You are not logged in.");
        this.isSaving = false;
        return;
      }

      const availabilityPayload = this.days
        .filter(day => day.morning || day.evening)
        .map(day => ({
          date: day.isoDate,
          slots: [
            ...(day.morning ? ['08:00 - 12:00'] : []),
            ...(day.evening ? ['16:00 - 21:00'] : [])
          ]
        }));

      try {
        await axios.post('http://127.0.0.1:5000/api/doctor/availability', 
          { availability: availabilityPayload }, 
          { 
            headers: { 
              'Authorization': token, // Correct header for your backend
              'Content-Type': 'application/json' 
            } 
          } 
        );

        alert('Availability updated successfully!');
        this.hideModal();
        this.$emit('availability-updated'); 

      } catch (err) {
        console.error("Save Error:", err);
        alert(err.response?.data?.msg || 'Failed to save availability.');
      } finally {
        this.isSaving = false;
      }
    }
  }
}
</script>

<style scoped>
.transition-btn {
  transition: all 0.2s ease-in-out;
  font-weight: 600;
  border-width: 2px;
}
.border {
  border: 1px solid #dee2e6 !important;
}
.rounded {
  border-radius: 10px !important;
}
</style>