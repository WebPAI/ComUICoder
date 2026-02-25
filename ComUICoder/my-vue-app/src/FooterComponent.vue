<template>
  <footer class="footer-container">
    <div class="footer-top">
      <div class="logo-placeholder">
        <img :src="`https://placehold.co/${logoPlaceholder.width}x${logoPlaceholder.height}/6c757d/6c757d`" alt="Company Logo" />
      </div>
      <form class="subscribe-form">
        <input type="email" placeholder="Enter your email*" />
        <div class="form-consent">
          <input type="checkbox" id="consent-checkbox" />
          <label for="consent-checkbox">By submitting this form, I agree to BidMachine’s Privacy Policy and consent to receive occasional product updates and communications.</label>
        </div>
        <button type="submit">Subscribe</button>
      </form>
    </div>
    <div class="footer-bottom">
      <div class="copyright">
        <p>{{ copyrightText }}</p>
      </div>
      <div class="links-address">
        <nav class="legal-links">
          <a v-for="link in legalLinks" :key="link.text" :href="link.href" :class="{ 'full-width': link.fullWidth }">{{ link.text }}</a>
        </nav>
        <p class="address">{{ address }}</p>
      </div>
      <div class="social-membership">
        <div class="social-icon">
          <img :src="`https://placehold.co/${socialIconPlaceholder.width}x${socialIconPlaceholder.height}/6c757d/6c757d`" alt="Social Icon" />
        </div>
        <div class="membership">
          <img :src="`https://placehold.co/${membershipInfo.logoPlaceholder.width}x${membershipInfo.logoPlaceholder.height}/6c757d/6c757d`" alt="Membership Logo" />
          <p>{{ membershipInfo.text }}</p>
        </div>
      </div>
    </div>
  </footer>
</template>

<script>
export default {
  name: 'FooterComponent',
  props: {
    logoPlaceholder: {
      type: Object,
      default: () => ({ width: 128, height: 128 })
    },
    copyrightText: {
      type: String,
      required: true
    },
    legalLinks: {
      type: Array,
      required: true
    },
    address: {
      type: String,
      required: true
    },
    socialIconPlaceholder: {
      type: Object,
      default: () => ({ width: 24, height: 24 })
    },
    membershipInfo: {
      type: Object,
      required: true
    }
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap');

.footer-container {
  background-color: #1a1d20;
  color: #adb5bd;
  padding: 60px 80px;
  font-family: 'Inter', sans-serif;
  font-size: 14px;
}

.footer-top {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 100px;
  align-items: flex-start;
  padding-bottom: 40px;
  border-bottom: 1px solid #343a40;
}

.logo-placeholder img {
  display: block;
}

.subscribe-form {
  max-width: 400px;
}

.subscribe-form input[type="email"] {
  width: 100%;
  padding: 12px 16px;
  background-color: #212529;
  border: 1px solid #495057;
  border-radius: 8px;
  color: #fff;
  font-size: 16px;
  margin-bottom: 16px;
  box-sizing: border-box;
}

.subscribe-form input[type="email"]::placeholder {
  color: #6c757d;
}

.form-consent {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 10px;
  align-items: start;
  margin-bottom: 24px;
}

.form-consent input[type="checkbox"] {
  margin-top: 2px;
  width: 16px;
  height: 16px;
}

.form-consent label {
  font-size: 12px;
  line-height: 1.5;
  color: #6c757d;
}

.subscribe-form button {
  background-color: #0d6efd;
  color: #fff;
  border: none;
  padding: 12px 32px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
}

.footer-bottom {
  padding-top: 40px;
  display: grid;
  grid-template-columns: 200px 1fr auto;
  gap: 100px;
  align-items: start;
}

.copyright p {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #fff;
}

.links-address {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.legal-links {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px 30px;
  max-width: 400px;
}

.legal-links a {
  color: #fff;
  text-decoration: none;
  font-weight: 500;
}

.legal-links a:hover {
  text-decoration: underline;
}

.legal-links a.full-width {
  grid-column: 1 / -1;
}

.address {
  margin: 0;
  line-height: 1.6;
  white-space: pre-line;
}

.social-membership {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 40px;
}

.social-icon img {
  display: block;
}

.membership {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 15px;
  align-items: center;
}

.membership img {
  display: block;
}

.membership p {
  margin: 0;
  line-height: 1.5;
  white-space: pre-line;
}
</style>