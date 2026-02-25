<template>
  <div class="ad-formats-section">
    <h2 class="title">{{ title }}</h2>
    <div class="content-grid">
      <div class="left-panel">
        <p class="description">{{ description }}</p>
        <div class="ad-types-list">
          <button
            v-for="(adType, index) in adTypes"
            :key="index"
            class="ad-type-button"
            :class="{ active: activeIndex === index }"
            @click="setActive(index)"
          >
            {{ adType.name }}
          </button>
        </div>
      </div>
      <div class="right-panel">
        <div class="phone-mockup">
          <div class="phone-screen">
            <div class="screen-content">
              <div class="ad-placeholder large"></div>
              <div class="ad-placeholder large"></div>
              <div class="ad-placeholder large"></div>
              <div class="ad-placeholder text-block">
                <div class="line short"></div>
                <div class="line long"></div>
              </div>
              <div class="ad-placeholder medium-grid">
                <div class="img-placeholder-small"></div>
                <div class="text-placeholder-small">
                  <div class="line"></div>
                  <div class="line short"></div>
                </div>
              </div>
              <div class="ad-placeholder large"></div>
            </div>
          </div>
          <div class="phone-notch"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AdFormats',
  props: {
    title: {
      type: String,
      required: true,
    },
    description: {
      type: String,
      required: true,
    },
    adTypes: {
      type: Array,
      required: true,
    },
  },
  data() {
    return {
      activeIndex: 0,
    };
  },
  methods: {
    setActive(index) {
      this.activeIndex = index;
    },
  },
};
</script>

<style scoped>
.ad-formats-section {
  background-color: #200b3d;
  color: #ffffff;
  padding: 80px 60px;
  font-family: 'Inter', sans-serif;
  width: 100%;
  max-width: 1200px;
  box-sizing: border-box;
}

.title {
  font-size: 48px;
  font-weight: 700;
  text-align: center;
  margin-bottom: 60px;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 80px;
  align-items: center;
}

.left-panel {
  display: flex;
  flex-direction: column;
}

.description {
  font-size: 18px;
  line-height: 1.6;
  margin-bottom: 40px;
  color: #e0e0e0;
  max-width: 450px;
}

.ad-types-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.ad-type-button {
  background-color: #301655;
  border: 1px solid #4e3177;
  color: #ffffff;
  padding: 18px 25px;
  border-radius: 8px;
  text-align: left;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  width: 100%;
}

.ad-type-button:hover {
  background-color: #3f216b;
  border-color: #a391c0;
}

.ad-type-button.active {
  border-color: #ffffff;
  background-color: #3f216b;
}

.right-panel {
  display: flex;
  justify-content: center;
  align-items: center;
}

.phone-mockup {
  position: relative;
  width: 320px;
  height: 650px;
  background-color: #000000;
  border-radius: 45px;
  border: 10px solid #1a1a1a;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.4);
  padding: 5px;
}

.phone-screen {
  width: 100%;
  height: 100%;
  background-color: #e0f7fa;
  border-radius: 35px;
  overflow: hidden;
}

.phone-notch {
  position: absolute;
  top: 15px;
  left: 50%;
  transform: translateX(-50%);
  width: 130px;
  height: 30px;
  background-color: #000000;
  border-radius: 0 0 18px 18px;
}

.screen-content {
  padding: 25px 15px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.ad-placeholder {
  background-color: #b2ebf2;
  border-radius: 8px;
}

.ad-placeholder.large {
  height: 90px;
}

.ad-placeholder.text-block {
  height: 50px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.line {
  background-color: #80deea;
  height: 8px;
  border-radius: 4px;
}

.line.long {
  width: 90%;
}

.line.short {
  width: 60%;
}

.ad-placeholder.medium-grid {
  height: 70px;
  display: grid;
  grid-template-columns: 60px 1fr;
  gap: 10px;
  align-items: center;
  padding: 5px;
}

.img-placeholder-small {
  width: 60px;
  height: 60px;
  background-color: #80deea;
  border-radius: 6px;
}

.text-placeholder-small {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
</style>