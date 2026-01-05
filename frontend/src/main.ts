import './style.css'

const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000'

type Todo = { id: number; title: string; done: boolean }

const app = document.querySelector<HTMLDivElement>('#app')!
app.innerHTML = `
  <div class="container">
    <h1>My Todo App</h1>

    <form id="todo-form" class="row">
      <input id="title" placeholder="New todo..." required />
      <button type="submit">Add</button>
    </form>

    <p class="muted">API: <span id="api-url"></span></p>

    <ul id="list" class="list"></ul>
  </div>
`

document.querySelector('#api-url')!.textContent = API_URL

const listEl = document.querySelector<HTMLUListElement>('#list')!
const form = document.querySelector<HTMLFormElement>('#todo-form')!
const titleInput = document.querySelector<HTMLInputElement>('#title')!

async function fetchTodos() {
  const res = await fetch(`${API_URL}/todos`)
  if (!res.ok) throw new Error(await res.text())
  return (await res.json()) as Todo[]
}

async function addTodo(title: string) {
  const res = await fetch(`${API_URL}/todos`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, done: false }),
  })
  if (!res.ok) throw new Error(await res.text())
  return (await res.json()) as Todo
}

async function deleteTodo(id: number) {
  const res = await fetch(`${API_URL}/todos/${id}`, { method: 'DELETE' })
  if (!res.ok) throw new Error(await res.text())
}

async function toggleTodo(todo: Todo) {
  const res = await fetch(`${API_URL}/todos/${todo.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ done: !todo.done }),
  })
  if (!res.ok) throw new Error(await res.text())
}

function render(todos: Todo[]) {
  listEl.innerHTML = ''
  for (const t of todos) {
    const li = document.createElement('li')
    li.className = 'item'

    const left = document.createElement('div')
    left.className = 'left'

    const cb = document.createElement('input')
    cb.type = 'checkbox'
    cb.checked = t.done
    cb.addEventListener('change', async () => {
      await toggleTodo(t)
      await refresh()
    })

    const span = document.createElement('span')
    span.textContent = `#${t.id} — ${t.title}`
    span.className = t.done ? 'done' : ''

    left.appendChild(cb)
    left.appendChild(span)

    const btn = document.createElement('button')
    btn.textContent = 'Delete'
    btn.className = 'danger'
    btn.addEventListener('click', async () => {
      await deleteTodo(t.id)
      await refresh()
    })

    li.appendChild(left)
    li.appendChild(btn)
    listEl.appendChild(li)
  }
}

async function refresh() {
  try {
    const todos = await fetchTodos()
    render(todos)
  } catch (e: any) {
    listEl.innerHTML = `<li class="error">Error: ${String(e?.message || e)}</li>`
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault()
  const title = titleInput.value.trim()
  if (!title) return
  await addTodo(title)
  titleInput.value = ''
  await refresh()
})

refresh()
