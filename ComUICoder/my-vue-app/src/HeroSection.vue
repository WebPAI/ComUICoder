<template>
  <div class="hero-section" :style="{ backgroundColor: backgroundColor }">
    <div class="content-wrapper">
      <h1>{{ title }}</h1>
      <p>{{ description }}</p>
      <button>{{ buttonText }}</button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'HeroSection',
  props: {
    title: {
      type: String,
      required: true,
    },
    description: {
      type: String,
      required: true,
    },
    buttonText: {
      type: String,
      required: true,
    },
    backgroundColor: {
      type: String,
      required: true,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');

.hero-section {
  font-family: 'Inter', sans-serif;
  padding: 90px 20px;
  text-align: center;
  display: flex;
  justify-content: center;
  align-items: center;
}

.content-wrapper {
  max-width: 950px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

h1 {
  font-size: 56px;
  font-weight: 700;
  line-height: 1.2;
  margin: 0 0 24px 0;
  color: #FFFFFF;
}

p {
  font-size: 18px;
  line-height: 1.6;
  margin: 0 0 40px 0;
  max-width: 780px;
  color: #E0E0E0;
}

button {
  background-color: #0d6efd;
  color: #ffffff;
  border: none;
  border-radius: 8px;
  padding: 16px 32px;
  font-size: 18px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

button:hover {
  background-color: #0b5ed7;
}
</style>