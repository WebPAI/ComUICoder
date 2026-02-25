<script setup>defineOptions({
  name: "App"
})

import NavigationBar from './NavigationBar.vue';

import HeroSection from './HeroSection.vue';

const heroData = {
  title: 'Why buy users the old way? Go direct with BidMachine UA',
  description: 'BidMachine User Acquisition is the transparent performance DSP built for scale powered by premium SDK supply and full service support. Skip the exchanges. Run smarter, more efficient campaigns with high-quality traffic that performs.',
  buttonText: 'Book a Call',
  backgroundColor: '#4a3f6b',
};

import FooterComponent from './FooterComponent.vue';

const logoPlaceholder = { width: 128, height: 128 };
const copyrightText = '© 2025 BidMachine Inc.';
const legalLinks = [
  { text: 'Privacy policy', href: '#', fullWidth: false },
  { text: 'Terms of Service', href: '#', fullWidth: false },
  { text: 'CCPA Privacy Policy', href: '#', fullWidth: false },
  { text: 'SDK License Agreement', href: '#', fullWidth: false },
  { text: 'Report an IT Vulnerability', href: '#', fullWidth: true },
];
const address = '1640 Boro Place, 4th Floor\nMcLean, Virginia 22102, USA';
const socialIconPlaceholder = { width: 24, height: 24 };
const membershipInfo = {
  logoPlaceholder: { width: 40, height: 40 },
  text: 'Member of the Interactive\nAdvertising Bureau'
};

import Hero_2 from './Hero_2.vue';

const title = 'BidMachine UA helps you scale smarter';
const subtitle = 'Run a modern UA strategy with a DSP built for performance and efficiency.';

import StatItem from './StatItem.vue';

const stats = [
  { value: '700M+', label: 'DAU' },
  { value: '20B+', label: 'Monthly<br>impressions' }
];

import SectionTitleBanner from './SectionTitleBanner.vue';

const title_1 = 'Premium SDK supply at global scale';

import StatementList from './StatementList.vue';

const statements = [
  {
    text: 'Scaling performance is getting harder. Most DSPs buy from the same exchanges, pass on hidden fees, and lock you into black-box bidding.'
  },
  {
    text: 'You’re left with less visibility, less control and diminishing ROAS.'
  },
  {
    text: 'It’s time to rethink your user acquisition strategy.'
  }
];

import InfoCard_1 from "./InfoCard_1.vue";

const cards = [
  {
    title: "Premium SDK supply",
    description: "Access high-quality SDK supply directly through BidMachine for consistent, high-performing traffic across Tier 1 markets. With fewer intermediaries and lower platform fees, every dollar goes further.",
  },
  {
    title: "Flexible goal optimization",
    description: "Whether you're optimizing for installs, events, or ROAS, BidMachine UA adapts with real-time machine learning and manual tuning. Get the performance you need without sacrificing control or stability.",
  },
  {
    title: "Full service & support",
    description: "You're not left to figure it out alone. Your dedicated AM handles setup, creative testing, and daily performance optimization based on real campaign signals, giving you greater visibility and control every step of the way.",
  },
];

import ComparisonTable from "./ComparisonTable.vue";

const title_2 = "How BidMachine UA compares with other DSPs";

const columns = [
  { name: "BidMachine UA" },
  { name: "Traditional DSPs" },
];

const rows = [
  {
    feature: "Inventory",
    values: ["SDK-direct, Tier 1 premium supply", "Exchange-only, mixed quality"],
  },
  {
    feature: "Fees",
    values: ["No exchange or platform markups", "Hidden platform + exchange fees"],
  },
  {
    feature: "Optimization",
    values: ["ML + manual controls", "Black-box automation"],
  },
  {
    feature: "Visibility",
    values: ["Transparent reporting and control", "Limited insight and control"],
  },
  {
    feature: "Support",
    values: ["Dedicated account manager", "Minimal or automated"],
  },
];

const buttonText = "Book a Call";

import AdFormats from './AdFormats.vue';

const title_3 = 'Supported ad formats';
const description = 'Drive engagement and maximize revenue with our proven mobile ad formats.';
const adTypes = [
  { name: 'Playable Ads' },
  { name: 'Rewarded Video' },
  { name: 'Interstitials' },
  { name: 'Banner Ads' },
  { name: 'Native Ads' },
  { name: 'MRAID' },
];

import CaseStudySection from './CaseStudySection.vue';

const title_4 = "How X-Flow boosted ROAS by 34% with SDK-direct traffic";
const subtitle_1 = "X-Flow partnered with <b>BidMachine UA</b> to break through ROAS plateaus.";
const introText = "By shifting budget from exchanges to SDK-direct supply, they:";
const achievements = [
  "Reduced CPI by <b>27%</b>",
  "Improved D7 ROAS by <b>34%</b>",
  "Launched 3 new ad formats in under 30 days",
];

import CallToActionBlock from './CallToActionBlock.vue';

const title_5 = "Ready to scale smarter?";
const subtitle_2 = "Stop wasting spend. Start acquiring high-quality users with SDK-direct efficiency.";
const buttonText_1 = "Sign Up";
</script>

<template>
  <div id="app-container">
    <section class="section bg-purple section-first">
      <div class="container">
        <div class="header_placeholder">
<div style="background-color: transparent;">
    <NavigationBar theme="grey" />
  </div>
</div>
        <div class="hero_section_placeholder">
<div class="container-1">
    <HeroSection
      :title="heroData.title"
      :description="heroData.description"
      :buttonText="heroData.buttonText"
      :backgroundColor="heroData.backgroundColor"
    />
  </div>
</div>
        <div class="section_header_placeholder">
<div>
    <SectionTitleBanner :title="title_1" />
  </div>
</div>
        <div class="statistic_card_placeholder">
<div class="stats-section">
    <StatItem
      v-for="(stat, index) in stats"
      :key="index"
      :value="stat.value"
      :label="stat.label"
    />
  </div>
</div>
      </div>
    </section>

    <section class="section bg-light-gray">
      <div class="container">
        <h2 class="section-title">Why performance UA needs a rethink</h2>
        <div class="content_section_placeholder">
<div class="content-section-container">
    <StatementList :items="statements" />
  </div>
</div>
      </div>
    </section>

    <section class="section bg-purple">
      <div class="container">
        <div class="hero_section_1_placeholder">
<div>
    <Hero_2 :title="title" :subtitle="subtitle" />
  </div>
</div>
        <div class="feature_card_placeholder">
<div class="feature-card-section">
    <InfoCard_1
      v-for="card in cards"
      :key="card.title"
      :title="card.title"
      :description="card.description"
    />
  </div>
</div>
      </div>
    </section>

    <section class="section bg-light-gray">
      <div class="container">
        <div class="comparison_section_placeholder">
<div class="page-container">
    <ComparisonTable
      :title="title_2"
      :columns="columns"
      :rows="rows"
      :buttonText="buttonText"
      :highlightedColumnIndex="0"
    />
  </div>
</div>
      </div>
    </section>

    <section class="section bg-purple">
      <div class="container">
        <div class="ad_formats_section_placeholder">
<div class="container-3">
    <AdFormats
      :title="title_3"
      :description="description"
      :ad-types="adTypes"
    />
  </div>
</div>
      </div>
    </section>

    <section class="section bg-light-gray">
      <div class="container">
        <div class="case_study_section_placeholder">
<div class="container-4">
    <CaseStudySection
      :title="title_4"
      :subtitle="subtitle_1"
      :introText="introText"
      :achievements="achievements"
    />
  </div>
</div>
        <div class="call_to_action_section_placeholder">
<div class="container-5">
    <CallToActionBlock
      :title="title_5"
      :subtitle="subtitle_2"
      :buttonText="buttonText_1"
    />
  </div>
</div>
      </div>
    </section>

    <footer class="section bg-dark-gray">
      <div class="container">
        <div class="footer_placeholder">
<div class="container-2">
    <FooterComponent
      :logoPlaceholder="logoPlaceholder"
      :copyrightText="copyrightText"
      :legalLinks="legalLinks"
      :address="address"
      :socialIconPlaceholder="socialIconPlaceholder"
      :membershipInfo="membershipInfo"
    />
  </div>
</div>
      </div>
    </footer>
  </div>
</template>

<style scoped>@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');

* {
  box-sizing: border-box;
}

body, html {
  margin: 0;
  padding: 0;
}

#app-container {
  font-family: 'Inter', sans-serif;
  text-align: center;
  width: 100%;
}

.section {
  padding: 80px 20px;
  width: 100%;
}

.section-first {
  padding-top: 40px;
}

.container {
  max-width: 1140px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.bg-purple {
  background-color: #2A214D;
}

.bg-light-gray {
  background-color: #F5F7F8;
}

.bg-dark-gray {
  background-color: #2C2C38;
}

.section-title {
  font-size: 28px;
  font-weight: 700;
  color: #2A214D;
  margin-bottom: 50px;
}

.header_placeholder,
.hero_section_placeholder,
.section_header_placeholder,
.statistic_card_placeholder,
.content_section_placeholder,
.hero_section_1_placeholder,
.feature_card_placeholder,
.comparison_section_placeholder,
.ad_formats_section_placeholder,
.case_study_section_placeholder,
.call_to_action_section_placeholder,
.footer_placeholder {
  background-color: transparent;
}

.header_placeholder {
  min-height: 36px;
  min-width: 320px;
  margin-bottom: 60px;
}

.hero_section_placeholder {
  min-height: 180px;
  min-width: 480px;
  margin-bottom: 80px;
}

.section_header_placeholder {
  min-height: 30px;
  min-width: 280px;
  margin-bottom: 25px;
}

.statistic_card_placeholder {
  min-height: 160px;
  min-width: 480px;
}

.content_section_placeholder {
  min-height: 240px;
  min-width: 640px;
}

.hero_section_1_placeholder {
  min-height: 30px;
  min-width: 280px;
  margin-bottom: 25px;
}

.feature_card_placeholder {
  min-height: 220px;
  min-width: 480px;
}

.comparison_section_placeholder {
  min-height: 320px;
  min-width: 640px;
}

.ad_formats_section_placeholder {
  min-height: 380px;
  min-width: 640px;
}

.case_study_section_placeholder {
  min-height: 320px;
  min-width: 640px;
  margin-bottom: 50px;
}

.call_to_action_section_placeholder {
  min-height: 100px;
  min-width: 400px;
}

.footer_placeholder {
  min-height: 250px;
  min-width: 800px;
}

.container-1 {
  background-color: transparent;
  width: 100%;
  height: 100%;
}

.container-2 {
  background-color: transparent;
  width: 100%;
  width: 100%;
  height: 100%;
}

.stats-section {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
  background-color: transparent;
  padding: 20px;
  width: 100%;
  box-sizing: border-box;
  width: 100%;
  height: 100%;
}

.content-section-container {
  background-color: transparent;
  padding: 20px;
  max-width: 1100px;
  margin: 0 auto;
  width: 100%;
  height: 100%;
}

.feature-card-section {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  padding: 20px;
  background-color: transparent;
  width: 100%;
  height: 100%;
}

.page-container {
  background-color: #F7FAFC;
  padding: 20px;
  width: 100%;
  height: 100%;
}

@import url('https://fonts.googleapis-1.com-1/css2?family=Inter:wght@400;500;700&display=swap');

.container-3 {
  background-color: transparent;
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
}

.container-4 {
  background-color: transparent;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  width: 100%;
  height: 100%;
}

.container-5 {
  background-color: transparent;
  width: 100%;
  width: 100%;
  height: 100%;
}
</style>