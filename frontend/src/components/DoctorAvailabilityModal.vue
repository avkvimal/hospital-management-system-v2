<template>
  <div class="modal fade" ref="modalRef" tabindex="-1" data-bs-backdrop="static">
    <div class="modal-dialog modal-dialog-centered modal-lg">
      <div class="modal-content border-0 shadow-lg">
        
        <!-- Modal Header -->
        <div class="modal-header bg-primary text-white border-0">
          <div>
            <h5 class="modal-title fw-bold mb-1">
              <i class="bi bi-calendar-week me-2"></i>Manage Your Availability
            </h5>
            <p class="mb-0 small opacity-75">Set your schedule for the next 7 days</p>
          </div>
          <button type="button" class="btn-close btn-close-white" @click="hideModal"></button>
        </div>

        <!-- Modal Body -->
        <div class="modal-body p-4">
          
          <!-- Loading State -->
          <div v-if="isLoading" class="text-center py-5">
            <div class="spinner-border text-primary mb-3" role="status" style="width: 3rem; height: 3rem;">
              <span class="visually-hidden">Loading...</span>
            </div>
            <p class="text-muted fw-medium">Loading your schedule...</p>
          </div>

          <!-- Content -->
          <div v-else>
            <!-- Instructions -->
            <div class="alert alert-info border-0 mb-4" role="alert">
              <div class="d-flex align-items-center">
                <i class="bi bi-info-circle-fill fs-4 me-3"></i>
                <div>
                  <p class="mb-0 fw-semibold">Click on time slots to toggle availability</p>
                  <small class="text-muted">Green = Available | Red = Not Available</small>
                </div>
              </div>
            </div>

            <!-- Days Schedule -->
            <div class="row g-3">
              <div v-for="day in days" :key="day.isoDate" class="col-12">
                <div class="card border-0 shadow-sm h-100">
                  <div class="card-body p-3">
                    <div class="row align-items-center g-2">
                      
                      <!-- Date Column -->
                      <div class="col-12 col-md-3 text-center text-md-start mb-2 mb-md-0">
                        <div class="d-flex align-items-center justify-content-center justify-content-md-start">
                          <div class="bg-primary bg-opacity-10 rounded p-2 me-2">
                            <i class="bi bi-calendar3 text-primary fs-5"></i>
                          </div>
                          <div>
                            <div class="fw-bold text-dark">{{ day.displayDate }}</div>
                            <div class="badge bg-secondary bg-opacity-25 text-dark">{{ day.dayName }}</div>
                          </div>
                        </div>
                      </div>

                      <!-- Morning Slot -->
                      <div class="col-6 col-md-4">
                        <button
                          @click="toggleSlot(day, 'morning')"
                          class="btn w-100 py-2 fw-semibold"
                          :class="day.morning ? 'btn-success' : 'btn-outline-danger'"
                        >
                          <i :class="day.morning ? 'bi bi-check-circle-fill' : 'bi bi-x-circle'" class="me-1"></i>
                          <span class="d-none d-sm-inline">Morning</span>
                          <div class="small">08:00 - 12:00</div>
                        </button>
                      </div>

                      <!-- Evening Slot -->
                      <div class="col-6 col-md-4">
                        <button
                          @click="toggleSlot(day, 'evening')"
                          class="btn w-100 py-2 fw-semibold"
                          :class="day.evening ? 'btn-success' : 'btn-outline-danger'"
                        >
                          <i :class="day.evening ? 'bi bi-check-circle-fill' : 'bi bi-x-circle'" class="me-1"></i>
                          <span class="d-none d-sm-inline">Evening</span>
                          <div class="small">16:00 - 21:00</div>
                        </button>
                      </div>

                      <!-- Status Badge -->
                      <div class="col-12 col-md-1 text-center d-none d-md-block">
                        <span v-if="day.morning || day.evening" class="badge bg-success rounded-circle p-2">
                          <i class="bi bi-check-lg"></i>
                        </span>
                        <span v-else class="badge bg-secondary rounded-circle p-2 opacity-50">
                          <i class="bi bi-dash"></i>
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Legend -->
            <div class="card border-0 bg-light mt-4">
              <div class="card-body py-3">
                <div class="row align-items-center text-center">
                  <div class="col-12 col-md-4 mb-2 mb-md-0">
                    <span class="fw-semibold text-muted me-2">Note:</span>
                  </div>
                  <div class="col-6 col-md-4">
                    <span class="badge bg-success bg-opacity-75 px-3 py-2">
                      <i class="bi bi-check-circle-fill me-1"></i>Available
                    </span>
                  </div>
                  <div class="col-6 col-md-4">
                    <span class="badge bg-danger bg-opacity-75 px-3 py-2">
                      <i class="bi bi-x-circle me-1"></i>Not Available
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Modal Footer -->
        <div class="modal-footer border-0 bg-light">
          <div class="w-100 d-flex justify-content-between align-items-center">
            <button @click="hideModal" class="btn btn-outline-secondary px-4" :disabled="isSaving">
              <i class="bi bi-x-lg me-2"></i>Cancel
            </button>
            <button 
              @click="saveAvailability" 
              class="btn btn-primary px-5 shadow-sm" 
              :disabled="isSaving || isLoading"
            >
              <span v-if="isSaving">
                <span class="spinner-border spinner-border-sm me-2"></span>
                Saving...
              </span>
              <span v-else>
                <i class="bi bi-check-circle me-2"></i>Update Schedule
              </span>
            </button>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap';

export default {
  name: 'DoctorAvailabilityModal',
  data() {
    return {
      days: [],
      modalInstance: null,
      isSaving: false,
      isLoading: false
    };
  },
  mounted() {
    this.modalInstance = new Modal(this.$refs.modalRef);
  },
  methods: {
    async open() {
      this.generateDays(); // Generate next 7 days from TODAY
      this.modalInstance.show();
      await this.fetchAvailability();
    },
    
    hideModal() {
      this.modalInstance.hide();
    },

    generateDays() {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      
      const newDays = [];
      const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

      for (let i = 0; i < 7; i++) {
        const date = new Date(today);
        date.setDate(today.getDate() + i);
        
        const displayDate = date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
        const isoDate = date.toISOString().split('T')[0]; // YYYY-MM-DD format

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
      
      try {
        const response = await this.$axios.get('/api/doctor/availability');
        const savedData = response.data;

        // savedData is array like: [{"date": "2025-11-30", "slots": ["08:00 - 12:00", "16:00 - 21:00"]}, ...]
        if (Array.isArray(savedData)) {
          this.days.forEach(day => {
            const savedDay = savedData.find(d => d.date === day.isoDate);
            if (savedDay && savedDay.slots) {
              // Check if morning slot exists
              if (savedDay.slots.includes('08:00 - 12:00')) {
                day.morning = true;
              }
              // Check if evening slot exists
              if (savedDay.slots.includes('16:00 - 21:00')) {
                day.evening = true;
              }
            }
          });
        }
      } catch (err) {
        console.error("Failed to load availability:", err);
        // If error, just keep all slots as false (user can set new availability)
      } finally {
        this.isLoading = false;
      }
    },

    toggleSlot(day, period) {
      if (period === 'morning') {
        day.morning = !day.morning;
      } else if (period === 'evening') {
        day.evening = !day.evening;
      }
    },

    async saveAvailability() {
      this.isSaving = true;
      
      // Build payload: only include days that have at least one slot selected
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
        await this.$axios.post('/api/doctor/availability', 
          { availability: availabilityPayload }
        );

        alert('Availability updated successfully!');
        this.hideModal();
        this.$emit('availability-updated'); // Refresh parent dashboard

      } catch (err) {
        console.error("Save Error:", err);
        alert('❌ ' + (err.response?.data?.msg || 'Failed to save availability.'));
      } finally {
        this.isSaving = false;
      }
    }
  }
}
</script>