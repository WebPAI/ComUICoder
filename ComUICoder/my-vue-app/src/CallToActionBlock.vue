<template>
  <div class="cta-section">
    <h2 class="cta-title">{{ title }}</h2>
    <p class="cta-subtitle">{{ subtitle }}</p>
    <button class="cta-button">{{ buttonText }}</button>
  </div>
</template>

<script>
export default {
  name: 'CallToActionBlock',
  props: {
    title: {
      type: String,
      required: true,
    },
    subtitle: {
      type: String,
      required: true,
    },
    buttonText: {
      type: String,
      required: true,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700;800&display=swap');

.cta-section {
  background-color: #F3F6FD;
  padding: 80px 20px;
  text-align: center;
  font-family: 'Inter', sans-serif;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.cta-title {
  font-size: 48px;
  font-weight: 800;
  color: #2C0B58;
  margin: 0 0 24px;
}

.cta-subtitle {
  font-size: 20px;
  color: #374151;
  max-width: 650px;
  margin: 0 auto 40px;
  line-height: 1.6;
}

.cta-button {
  background-color: #1D63FF;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 16px 48px;
  font-size: 18px;
  font-weight: 700;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.cta-button:hover {
  background-color: #004de8;
}
</style>