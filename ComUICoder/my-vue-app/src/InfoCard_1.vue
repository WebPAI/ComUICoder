<template>
  <div class="info-card">
    <div class="icon-placeholder"></div>
    <h3 class="card-title">{{ title }}</h3>
    <p class="card-description">{{ description }}</p>
  </div>
</template>

<script>
export default {
  name: "InfoCard_1",
  props: {
    title: {
      type: String,
      required: true,
    },
    description: {
      type: String,
      required: true,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');

.info-card {
  background-color: #2a0e4a;
  border: 1px solid #4a2e6a;
  border-radius: 12px;
  padding: 40px;
  color: #ffffff;
  font-family: 'Inter', sans-serif;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.icon-placeholder {
  width: 40px;
  height: 40px;
  background-color: #808080;
  margin-bottom: 32px;
}

.card-title {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.2;
  margin: 0 0 16px 0;
}

.card-description {
  font-size: 16px;
  line-height: 1.6;
  color: #e0e0e0;
  margin: 0;
}
</style>