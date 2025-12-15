# MAD 2 Viva Preparation Guide
## Vehicle Parking Management System

> **Note**: This guide is based on YOUR actual project implementation. All answers reference your specific codebase at `c:\Users\rayne\Downloads\MAD 2\project\`

---

## Table of Contents
1. [Vue.js & Frontend](#vuejs--frontend)
2. [Flask & Backend](#flask--backend)
3. [Database & SQLAlchemy](#database--sqlalchemy)
4. [Celery & Background Jobs](#celery--background-jobs)
5. [Redis & Caching](#redis--caching)
6. [Security & Authentication](#security--authentication)
7. [HTTP Methods & REST API](#http-methods--rest-api)
8. [General Web Development](#general-web-development)
9. [Project-Specific Features](#project-specific-features)

---

## Vue.js & Frontend

### Q: What is Vue?
**Answer**: Vue.js (or Vue) is a progressive JavaScript framework for building user interfaces. It is designed to be incrementally adoptable, meaning you can use it for just a small part of your page or for a full-fledged Single Page Application (SPA).

**In your project**: You are using Vue.js version 3.5.24 (from `package.json`) with Vite as the build tool. Your frontend is located in `frontend/src/` and contains multiple components like `Login.vue`, `AdminDashboard.vue`, `UserDashboard.vue`, etc.

---

### Q: What is a reactive framework? (What is reactivity in Vue?)
**Answer**: A reactive framework automatically updates the user interface (UI) when the underlying data changes. This is called "reactivity". In Vue.js, when you change a data property, Vue automatically re-renders the parts of the UI that depend on that data.

**In your project**: For example, in `Login.vue`, when you update `form.email` or `form.password` using `v-model`, Vue automatically syncs the input fields with the data. When the user types in the email field, the `form.email` data property is automatically updated.

---

### Q: What is Vue CLI and Vue CDN? What's the difference?
**Answer**: 
- **Vue CDN (Content Delivery Network)**: This means including Vue.js by adding a `<script>` tag in your HTML file that points to a remote URL hosting Vue.js. This is quick and easy for small projects or learning, but doesn't include build tools or features like Single File Components (.vue files).
  
- **Vue CLI (Command Line Interface)**: This is a full-featured development environment for Vue.js. It provides project scaffolding, hot-reload during development, build optimization, and supports Single File Components (.vue files). It's used for larger, production-ready applications.

**In your project**: You are **NOT** using Vue CLI. You are using **Vite** as your build tool (from `package.json` and `vite.config.js`). Vite is a modern, faster alternative to Vue CLI. You have Single File Components (.vue files) in your project.

---

### Q: What are Vue lifecycle hooks? Which ones have you used?
**Answer**: Vue lifecycle hooks are special methods that get called at different stages of a component's life. The main lifecycle hooks are:

1. **beforeCreate**: Called before the component is created
2. **created**: Called after the component is created (data is reactive, but DOM not mounted)
3. **beforeMount**: Called before the component is mounted to the DOM
4. **mounted**: Called after the component is mounted to the DOM (you can access the DOM here)
5. **beforeUpdate**: Called before the component re-renders due to data changes
6. **updated**: Called after the component re-renders
7. **beforeUnmount**: Called before the component is destroyed
8. **unmounted**: Called after the component is destroyed

**In your project**: Looking at your code, you're not explicitly using lifecycle hooks in your components. However, you could add them if needed. For example, in `UserDashboard.vue`, you might use `mounted()` to fetch parking lots when the component loads.

**Common use case example**:
```javascript
export default {
  mounted() {
    // This runs when component is added to the page
    this.fetchParkingLots()
  }
}
```

---

### Q: What is v-if and v-show? What's the difference?
**Answer**: 
- **v-if**: Conditionally renders an element. If the condition is false, the element is completely removed from the DOM (not rendered at all).
- **v-show**: Conditionally displays an element. The element is always rendered in the DOM, but its CSS `display` property is toggled between `none` and its original value.

**Difference**:
- `v-if` has higher toggle cost (removing/adding elements to DOM is expensive)
- `v-show` has higher initial render cost (element is always in DOM)
- Use `v-if` if the condition rarely changes
- Use `v-show` if you toggle frequently

**In your project**: You use `v-if` in your components. For example, in `Login.vue` line 39:
```html
<span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
```
This shows a loading spinner only when `loading` is true.

---

### Q: What is v-model? (Data binding in Vue)
**Answer**: `v-model` creates a two-way data binding on form input elements. It automatically syncs the input value with a data property.

**In your project**: You use `v-model` extensively in your forms. For example, in `Login.vue` lines 15 and 26:
```html
<input type="email" v-model="form.email" ... >
<input type="password" v-model="form.password" ... >
```
When the user types in the email field, `form.email` is automatically updated, and vice versa.

---

### Q: What is v-bind? What's the difference between v-bind and v-model?
**Answer**: 
- **v-bind**: Creates a one-way binding from data to the DOM. It binds an attribute or property to an expression. Short syntax is `:` (colon).
- **v-model**: Creates a two-way binding for form inputs (data ↔ DOM).

**Difference**: `v-bind` is one-way (data → DOM), while `v-model` is two-way (data ↔ DOM).

**In your project**: You use `v-bind` (`:`) in `Login.vue` line 38:
```html
<button :disabled="loading">
```
This binds the `disabled` attribute to the `loading` data property (one-way).

---

### Q: What are Vue directives? What is v-for?
**Answer**: Vue directives are special attributes with the `v-` prefix that tell Vue to do something to a DOM element. Common directives:
- `v-if`, `v-show`: Conditional rendering
- `v-for`: Loop rendering
- `v-model`: Two-way binding
- `v-bind` (`:`): Attribute binding
- `v-on` (`@`): Event binding

**v-for**: Used to render a list of items by looping over an array.

**Example from typical Vue usage**:
```html
<div v-for="lot in parkingLots" :key="lot.id">
  {{ lot.prime_location_name }}
</div>
```

---

### Q: What is v-cloak?
**Answer**: `v-cloak` is a directive that hides the element until Vue finishes compiling it. It's used to prevent the "flash of uncompiled content" (showing `{{ }}` mustache syntax before Vue processes it).

**Usage**:
```html
<div v-cloak>
  {{ message }}
</div>
```

```css
[v-cloak] { display: none; }
```

**In your project**: You don't appear to use `v-cloak`, which is fine since you're using Vite with Vue 3 and Single File Components, which don't have this issue.

---

### Q: What are props in Vue? How do you pass data from parent to child?
**Answer**: Props (short for "properties") are custom attributes you can register on a component. They allow you to pass data from a parent component to a child component.

**Example**:
```javascript
// Parent component
<ChildComponent :parking-lot="selectedLot" />

// Child component
export default {
  props: ['parkingLot'],  // or props: { parkingLot: Object }
  mounted() {
    console.log(this.parkingLot)
  }
}
```

**In your project**: Your project uses a simpler architecture with `$emit` for child-to-parent communication. For example, in `Login.vue` line 71-72:
```javascript
this.$emit('user-updated', response.data.user)
this.$emit('message', 'Login successful!', 'success')
```

---

### Q: What are slots in Vue?
**Answer**: Slots are a way to pass template content from a parent component to a child component. They're like "holes" in the child component where the parent can inject content.

**Example**:
```html
<!-- Child component -->
<div class="card">
  <slot></slot>  <!-- Content from parent goes here -->
</div>

<!-- Parent component -->
<CardComponent>
  <h1>This content will go in the slot</h1>
</CardComponent>
```

**In your project**: You don't appear to use slots in your current implementation.

---

### Q: What is Vue Router? What are routes in Vue?
**Answer**: Vue Router is the official routing library for Vue.js. It enables navigation between different "pages" or "views" in a Single Page Application (SPA) without reloading the page.

**Routes** are URL paths that map to specific components.

**In your project**: You use Vue Router version 4.2.4 (from `package.json`). In `Login.vue`, you use it for navigation (lines 76-78):
```javascript
if (response.data.user.is_admin) {
  this.$router.push('/admin/dashboard')
} else {
  this.$router.push('/user/dashboard')
}
```
This navigates to different routes based on whether the user is an admin or regular user.

---

### Q: What is async and await in JavaScript?
**Answer**: 
- **async**: A keyword that makes a function return a Promise. It allows you to use `await` inside it.
- **await**: A keyword that pauses the execution of an async function until a Promise is resolved.

Together, they make asynchronous code look and behave more like synchronous code, making it easier to read.

**In your project**: You use `async/await` in `Login.vue` line 67:
```javascript
async login() {
  this.loading = true
  try {
    const response = await this.$http.post('/api/auth/login', this.form)
    // ... handle response
  } catch (error) {
    // ... handle error
  }
}
```
This waits for the login API call to complete before proceeding.

---

### Q: What is a Single Page Application (SPA)?
**Answer**: A Single Page Application is a web application that loads a single HTML page and dynamically updates that page as the user interacts with the app. Instead of loading entire new pages from the server, the page is rewritten with new data from the server.

**Advantages**:
- Faster user experience (no full page reloads)
- Better for mobile applications
- Can work offline (with proper caching)

**In your project**: Your application IS a Single Page Application. The frontend runs on `http://localhost:5173` and uses Vue Router to navigate between different "pages" (Login, Dashboard, etc.) without reloading the entire page.

---

### Q: What is lazy loading in Vue?
**Answer**: Lazy loading (also called code splitting) means loading components or routes only when they're needed, rather than loading everything upfront. This improves initial load time.

**Example**:
```javascript
// Instead of this:
import UserDashboard from './components/UserDashboard.vue'

// Do this (lazy loading):
const UserDashboard = () => import('./components/UserDashboard.vue')
```

**In your project**: You don't appear to be using lazy loading currently, but you could implement it for better performance.

---

### Q: What is the difference between frontend and backend?
**Answer**: 
- **Frontend**: The client-side of an application that runs in the user's web browser. It handles the user interface and user interactions. Technologies: HTML, CSS, JavaScript, Vue.js, React, Angular.
  
- **Backend**: The server-side of an application that runs on a server. It handles business logic, database operations, authentication, and sends data to the frontend. Technologies: Python Flask, Node.js, Java Spring Boot, etc.

**In your project**:
- **Frontend**: Vue.js 3 application in `frontend/` folder, runs on port 5173
- **Backend**: Flask application in `backend/` folder, runs on port 5000

---

### Q: What is AJAX?
**Answer**: AJAX stands for **Asynchronous JavaScript And XML**. It's a technique for creating fast and dynamic web pages by allowing web pages to be updated asynchronously by exchanging small amounts of data with the server behind the scenes. This means parts of a web page can be updated without reloading the whole page.

**Modern alternative**: Today, we mostly use the Fetch API or libraries like Axios instead of the old XMLHttpRequest (original AJAX).

**In your project**: You use Axios (version 1.4.0) for making HTTP requests to your backend API. In `Login.vue` line 70:
```javascript
const response = await this.$http.post('/api/auth/login', this.form)
```

---

### Q: What are webhooks?
**Answer**: Webhooks are automated messages sent from apps when something happens. They're like "reverse APIs" - instead of you calling an API to get data, the server calls your endpoint to send you data when an event occurs.

**Example**: When a payment is successful, PayPal can send a webhook to your server to notify you.

**In your project**: You use a Google Chat webhook for sending notifications. In `tasks.py` lines 18-39, there's a function that sends messages to Google Chat:
```python
def send_google_chat_message(text):
    webhook_url = os.getenv('GOOGLE_CHAT_WEBHOOK')
    response = requests.post(webhook_url, json={'text': text}, ...)
```

---

### Q: What is CORS (Cross-Origin Resource Sharing)?
**Answer**: CORS is a security feature implemented by browsers that blocks web pages from making requests to a different domain than the one serving the web page, unless the server explicitly allows it.

**Example**: If your frontend runs on `http://localhost:5173` and tries to call an API on `http://localhost:5000`, the browser will block it unless the server at port 5000 has CORS enabled.

**In your project**: You have CORS configured in `app.py` line 80:
```python
CORS(app, supports_credentials=True, origins=["http://localhost:5173"])
```
This allows your frontend (running on port 5173) to make requests to your backend (running on port 5000).

---

(Continued in next section...)
