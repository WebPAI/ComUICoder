<template>
  <div class="title-banner">
    <h1 class="banner-text">{{ title }}</h1>
  </div>
</template>

<script>
export default {
  name: 'SectionTitleBanner',
  props: {
    title: {
      type: String,
      required: true,
    },
  },
};
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@700&display=swap');

.title-banner {
  background-color: #3a1d5c;
  padding: 32px 20px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.banner-text {
  color: #ffffff;
  font-family: 'Inter', sans-serif;
  font-size: 56px;
  font-weight: 700;
  line-height: 1.1;
  margin: 0;
  text-align: center;
}
</style>