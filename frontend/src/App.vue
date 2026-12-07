<script setup>
import { computed, nextTick, onMounted, reactive, ref } from 'vue'

const products = ref([])
const catalogLoading = ref(true)
const catalogError = ref('')
const search = ref('')
const category = ref('')
const failedImages = reactive(new Set())
const conversation = reactive({ messages: [], threadId: null, pending: false, error: '' })
const chatOpen = ref(false)
const chatLauncher = ref(null)
const chatInput = ref(null)
const transcript = ref(null)
const question = ref('')
const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

const categories = computed(() => [
  ...new Set(products.value.map((product) => product.category).filter(Boolean)),
].sort())

const visibleProducts = computed(() => {
  const term = search.value.trim().toLowerCase()
  return products.value.filter((product) =>
    (!category.value || product.category === category.value) &&
    (!term || [product.name, product.category, String(product.product_id)]
      .some((value) => value?.toLowerCase().includes(term))),
  )
})

async function responseJson(response) {
  if (!response.ok) {
    throw new Error('The request could not be completed. Please try again.')
  }
  return response.json()
}

async function loadCatalog() {
  catalogLoading.value = true
  catalogError.value = ''
  try {
    products.value = await responseJson(await fetch('/api/products'))
  } catch {
    catalogError.value = 'The catalog is temporarily unavailable.'
  } finally {
    catalogLoading.value = false
  }
}

async function openChat() {
  chatOpen.value = true
  await scrollChat()
  chatInput.value?.focus()
}

async function closeChat() {
  chatOpen.value = false
  await nextTick()
  chatLauncher.value?.focus()
}

function toggleChat() {
  return chatOpen.value ? closeChat() : openChat()
}

async function scrollChat() {
  await nextTick()
  if (transcript.value) {
    transcript.value.scrollTop = transcript.value.scrollHeight
  }
}

async function sendQuestion(text = question.value) {
  const chat = conversation
  const message = text.trim()
  if (chat.pending || !message) return

  question.value = ''
  chat.error = ''
  chat.pending = true
  chat.messages.push({ role: 'user', text: message })
  void nextTick(() => chatInput.value?.focus())
  void scrollChat()

  try {
    const result = await responseJson(await fetch('/api/agent/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message,
        thread_id: chat.threadId,
      }),
    }))

    chat.threadId = result.thread_id
    chat.messages.push({ role: 'assistant', text: result.reply })
  } catch {
    chat.error = 'HappySmartHome could not finish that request. Try sending your question again.'
    if (!question.value) {
      question.value = message
    }
  } finally {
    chat.pending = false
    void scrollChat()
  }
}

onMounted(loadCatalog)
</script>

<template>
  <header class="topbar">
    <div class="shell topbar-content">
      <a class="brand" href="./"><span class="brand-mark" aria-hidden="true">H</span>HappySmartHome</a>
      <a class="catalog-link" href="#catalog">Browse products <span aria-hidden="true">↓</span></a>
    </div>
  </header>

  <main class="shell">
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero-copy">
        <p class="hero-label">Smart home catalog</p>
        <h1 id="hero-title">Find the right<br />smart home gear.</h1>
        <p class="hero-description">Browse products, then ask about stock, suppliers, or what customers say.</p>
        <a class="hero-action" href="#catalog">Explore catalog <span aria-hidden="true">↓</span></a>
      </div>
      <dl v-if="products.length" class="hero-stats">
        <div><dt>Products</dt><dd>{{ products.length }}</dd></div>
        <div><dt>Categories</dt><dd>{{ categories.length }}</dd></div>
      </dl>
    </section>

    <section id="catalog" class="catalog" aria-labelledby="catalog-title">
      <div class="catalog-heading">
        <div>
          <h2 id="catalog-title">Explore products</h2>
          <p v-if="!catalogLoading && !catalogError" aria-live="polite">
            {{ visibleProducts.length }} of {{ products.length }} products
          </p>
        </div>
        <div class="filters">
          <label class="search-field">
            <span class="sr-only">Search products</span>
            <input v-model="search" type="search" placeholder="Search name or product ID" />
          </label>
          <label>
            <span class="sr-only">Product category</span>
            <select v-model="category">
              <option value="">All categories</option>
              <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
            </select>
          </label>
        </div>
      </div>

      <p v-if="catalogLoading" class="catalog-message" role="status">Loading products…</p>
      <div v-else-if="catalogError" class="catalog-message" role="alert">
        <p>{{ catalogError }}</p>
        <button class="secondary" type="button" @click="loadCatalog">Try again</button>
      </div>
      <div v-else-if="!visibleProducts.length" class="catalog-message">
        <p>No products match your search.</p>
        <button class="secondary" type="button" @click="search = ''; category = ''">Clear filters</button>
      </div>
      <div v-else class="product-grid">
        <article v-for="product in visibleProducts" :key="product.product_id" class="product-card">
          <div class="product-image">
            <img
              v-if="product.image_url && !failedImages.has(product.product_id)"
              :src="product.image_url"
              :alt="product.name"
              loading="lazy"
              referrerpolicy="no-referrer"
              @error="failedImages.add(product.product_id)"
            />
            <span v-else class="image-fallback">Image unavailable</span>
          </div>
          <div class="product-body">
            <p v-if="product.category" class="category">{{ product.category }}</p>
            <h3>{{ product.name }}</h3>
            <div class="product-facts">
              <strong>{{ money.format(product.unit_price) }}</strong>
              <span>{{ product.units_in_stock > 0 ? `${product.units_in_stock} in stock` : 'Out of stock' }}</span>
            </div>
          </div>
        </article>
      </div>
    </section>
  </main>

  <div class="chat-widget">
    <section
      id="support-chat"
      v-show="chatOpen"
      class="chat-panel"
      role="dialog"
      aria-labelledby="chat-title"
      @keydown.esc.stop="closeChat"
    >
      <header class="chat-header">
        <h2 id="chat-title">HappySmartHome Chat</h2>
        <button class="close-button" type="button" aria-label="Close chat" @click="closeChat">&times;</button>
      </header>

      <div ref="transcript" class="transcript" role="log" aria-label="Conversation">
        <p v-if="!conversation.messages.length" class="chat-intro">
          Ask about stock, suppliers, or reviews. Include a product name or ID to get started.
        </p>
        <div v-for="(message, index) in conversation.messages" :key="index" :class="['message', message.role]">
          <span class="sr-only">{{ message.role === 'user' ? 'You: ' : 'HappySmartHome: ' }}</span>{{ message.text }}
        </div>
        <p v-if="conversation.pending" class="chat-status" role="status"><span aria-hidden="true"></span>Looking up your answer&hellip;</p>
      </div>

      <form class="chat-form" @submit.prevent="sendQuestion()">
        <p v-if="conversation.error" class="chat-error" role="alert">{{ conversation.error }}</p>
        <div class="chat-input-row">
          <label class="sr-only" for="question">Your question</label>
          <input id="question" ref="chatInput" v-model="question" autocomplete="off" placeholder="Ask a question" />
          <button type="submit" :disabled="!question.trim() || conversation.pending">Send</button>
        </div>
      </form>
    </section>

    <button
      ref="chatLauncher"
      class="chat-launcher"
      type="button"
      aria-controls="support-chat"
      :aria-expanded="chatOpen"
      @click="toggleChat"
    >
      <span class="chat-icon" aria-hidden="true"></span>
      Chat
    </button>
  </div>
</template>
