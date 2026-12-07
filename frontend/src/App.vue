<script setup>
import { computed, nextTick, onMounted, reactive, ref } from 'vue'

const products = ref([])
const catalogLoading = ref(true)
const catalogError = ref('')
const search = ref('')
const category = ref('')
const failedImages = reactive(new Set())
const conversations = reactive(new Map())
const selected = ref(null)
const dialog = ref(null)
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

const conversation = computed(() => conversations.get(selected.value?.product_id))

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

function openChat(product) {
  selected.value = product
  question.value = ''
  if (!conversations.has(product.product_id)) {
    conversations.set(product.product_id, { messages: [], threadId: null, pending: false, error: '' })
  }
  dialog.value.showModal()
}

async function scrollChat() {
  await nextTick()
  if (transcript.value) {
    transcript.value.scrollTop = transcript.value.scrollHeight
  }
}

async function sendQuestion(text = question.value) {
  const product = selected.value
  const chat = conversation.value
  const message = text.trim()
  if (!product || !chat || chat.pending || !message) return

  question.value = ''
  chat.error = ''
  chat.pending = true
  chat.messages.push({ role: 'user', text: message })
  void scrollChat()

  try {
    const result = await responseJson(await fetch('/api/agent/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: `Selected product: ${product.name} (product ID ${product.product_id}).\nQuestion: ${message}`,
        thread_id: chat.threadId,
      }),
    }))

    chat.threadId = result.thread_id
    chat.messages.push({ role: 'assistant', text: result.reply })
  } catch {
    chat.error = 'Answerloom could not finish that request. Try sending your question again.'
    if (selected.value?.product_id === product.product_id && !question.value) {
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
      <a class="brand" href="./"><span class="brand-mark" aria-hidden="true">A</span>Answerloom</a>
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
            <button class="product-action" type="button" @click="openChat(product)">
              Ask about this product <span aria-hidden="true">↗</span>
            </button>
          </div>
        </article>
      </div>
    </section>
  </main>

  <dialog ref="dialog" class="chat-dialog" aria-labelledby="chat-title">
    <template v-if="selected && conversation">
      <header class="chat-header">
        <div>
          <p class="category">Product assistant</p>
          <h2 id="chat-title">{{ selected.name }}</h2>
          <p class="product-id">Product {{ selected.product_id }}</p>
        </div>
        <form method="dialog">
          <button class="close-button" type="submit" aria-label="Close product chat">×</button>
        </form>
      </header>

      <div ref="transcript" class="transcript" role="log" aria-label="Conversation">
        <div v-if="!conversation.messages.length" class="chat-starters">
          <p>What would you like to know?</p>
          <button type="button" @click="sendQuestion('Who supplies this product?')">Who supplies it?</button>
          <button type="button" @click="sendQuestion('What do reviewers say about this product?')">What do reviewers say?</button>
        </div>
        <div v-for="(message, index) in conversation.messages" :key="index" :class="['message', message.role]">
          <span class="sr-only">{{ message.role === 'user' ? 'You: ' : 'Answerloom: ' }}</span>{{ message.text }}
        </div>
        <p v-if="conversation.pending" class="chat-status" role="status"><span aria-hidden="true"></span>Looking up your answer…</p>
      </div>

      <form class="chat-form" @submit.prevent="sendQuestion()">
        <p v-if="conversation.error" class="chat-error" role="alert">{{ conversation.error }}</p>
        <div class="chat-input-row">
          <label class="sr-only" for="question">Your question</label>
          <input id="question" v-model="question" autocomplete="off" placeholder="Ask about this product" />
          <button type="submit" :disabled="!question.trim() || conversation.pending">Send</button>
        </div>
      </form>
    </template>
  </dialog>
</template>
