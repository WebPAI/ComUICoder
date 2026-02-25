<template>
  <div class="stat-card">
    <p class="stat-value">{{ value }}</p>
    <p class="stat-label" v-html="label"></p>
  </div>
</template>

<script>
export default {
  name: 'StatItem',
  props: {
    value: {
      type: String,
      required: true,
    },
    label: {
      type: String,
      required: true,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500&display=swap');

.stat-card {
  background-color: #2A1449;
  border-radius: 12px;
  padding: 48px 40px;
  border: 1px solid #412A63;
  font-family: 'Inter', sans-serif;
  box-sizing: border-box;
}

.stat-value {
  color: #FFFFFF;
  font-size: 72px;
  font-weight: 400;
  margin: 0 0 24px 0;
  line-height: 1;
  letter-spacing: -1px;
}

.stat-label {
  color: #00D1C5;
  font-size: 22px;
  font-weight: 500;
  margin: 0;
  line-height: 1.4;
}
</style>