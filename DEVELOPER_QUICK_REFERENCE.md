# Developer Quick Reference - Resource Management Best Practices

## 🎯 Quick Reference for Alpha Evolve v2.0

This guide provides quick reference for the resource management patterns implemented to fix leaks.

---

## 📋 Common Patterns

### 1. Database Sessions

**Always use this pattern:**

```python
session = self.get_session()
try:
    # Your database operations here
    session.add(object)
    session.commit()
    return result
except Exception:
    session.rollback()
    raise
finally:
    session.close()
```

**❌ DON'T:**
```python
with self.get_session() as session:  # Missing proper error handling
    session.add(object)
    session.commit()
```

---

### 2. aiohttp Sessions

**Always create session lazily and clean up:**

```python
async def _get_session(self):
    if self.session is None or self.session.closed:
        async with self._session_lock:
            if self.session is None or self.session.closed:
                self.session = aiohttp.ClientSession(
                    timeout=aiohttp.ClientTimeout(total=30)
                )
    return self.session

async def cleanup(self):
    if self.session and not self.session.closed:
        await self.session.close()
        await asyncio.sleep(0.25)  # Allow connections to close
    self.session = None
```

---

### 3. Bounded Collections

**Prevent unbounded growth:**

```python
def __init__(self, max_size=1000):
    self.items = []
    self.max_size = max_size

def add_item(self, item):
    self.items.append(item)
    if len(self.items) > self.max_size:
        self.items = self.items[-self.max_size:]  # Keep only recent
```

---

### 4. TTL-Based Caches

**Implement expiring caches:**

```python
def __init__(self):
    self.cache = {}
    self.timestamps = {}
    self.ttl_seconds = 3600  # 1 hour

def set(self, key, value):
    self._clean_expired()
    self.cache[key] = value
    self.timestamps[key] = datetime.utcnow()

def _clean_expired(self):
    now = datetime.utcnow()
    expired = [
        k for k, t in self.timestamps.items()
        if (now - t).total_seconds() > self.ttl_seconds
    ]
    for k in expired:
        self.cache.pop(k, None)
        self.timestamps.pop(k, None)
```

---

### 5. Background Task Management

**Track and cleanup background tasks:**

```python
def __init__(self):
    self._background_tasks = set()

async def start_background_work(self):
    task = asyncio.create_task(self._worker())
    self._background_tasks.add(task)
    task.add_done_callback(self._background_tasks.discard)

async def cleanup(self):
    for task in self._background_tasks:
        if not task.done():
            task.cancel()
    
    if self._background_tasks:
        await asyncio.gather(*self._background_tasks, return_exceptions=True)
```

---

### 6. WebSocket Connection Management

**Properly handle WebSocket lifecycle:**

```python
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "ping"})
    except WebSocketDisconnect:
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)
```

**Broadcasting with cleanup:**

```python
async def broadcast(message):
    dead_connections = []
    
    for conn in active_connections:
        try:
            await conn.send_json(message)
        except Exception:
            dead_connections.append(conn)
    
    for conn in dead_connections:
        if conn in active_connections:
            active_connections.remove(conn)
```

---

### 7. Matplotlib Figure Cleanup

**Always close figures:**

```python
try:
    plt.figure(figsize=(12, 8))
    # Your plotting code
    plt.savefig(output_path)
    plt.close('all')
except Exception as e:
    logger.error(f"Plot error: {e}")
finally:
    plt.close('all')  # Ensure cleanup even on error
```

---

## 🚨 Common Pitfalls to Avoid

### ❌ Pitfall 1: Unclosed Database Sessions
```python
# BAD
session = self.get_session()
session.add(object)
session.commit()
# Session never closed!
```

### ❌ Pitfall 2: Unbounded Lists/Dicts
```python
# BAD
self.history.append(event)  # Grows forever!
```

### ❌ Pitfall 3: Untracked Background Tasks
```python
# BAD
asyncio.create_task(worker())  # Task created but never cleaned up!
```

### ❌ Pitfall 4: Missing WebSocket Cleanup
```python
# BAD
try:
    while True:
        await websocket.receive_text()
except WebSocketDisconnect:
    pass  # Connection never removed from active list!
```

---

## ✅ Checklist for New Code

When adding new features, ensure:

- [ ] Database sessions are closed in finally blocks
- [ ] Collections have maximum size limits
- [ ] Caches have TTL/expiration
- [ ] Background tasks are tracked and cancelled
- [ ] WebSocket connections are removed on disconnect
- [ ] Files/handles are closed after use
- [ ] Heavy objects (matplotlib figures) are explicitly freed
- [ ] Cleanup methods are implemented for classes with resources
- [ ] Exceptions don't prevent cleanup (use finally)

---

## 🔧 Testing Your Code

### Test for Memory Leaks

```python
import psutil
import asyncio

async def test_memory_leak():
    process = psutil.Process()
    initial = process.memory_info().rss / 1024 / 1024  # MB
    
    # Run your code 1000 times
    for i in range(1000):
        await your_function()
    
    final = process.memory_info().rss / 1024 / 1024  # MB
    growth = final - initial
    
    print(f"Memory growth: {growth:.2f} MB")
    assert growth < 50, f"Memory leak detected: {growth:.2f} MB growth"
```

### Test for Resource Leaks

```python
async def test_resource_cleanup():
    agent = YourAgent()
    
    # Use the agent
    await agent.execute(task)
    
    # Cleanup
    await agent.cleanup()
    
    # Verify resources are released
    assert agent.session is None
    assert len(agent._background_tasks) == 0
    assert agent.cache == {}
```

---

## 📊 Monitoring in Production

### Key Metrics to Track

1. **Memory Usage**:
   ```python
   process = psutil.Process()
   memory_mb = process.memory_info().rss / 1024 / 1024
   ```

2. **Database Connection Pool**:
   ```python
   pool_size = engine.pool.size()
   checked_out = engine.pool.checkedout()
   ```

3. **Active WebSocket Connections**:
   ```python
   active_count = len(active_connections)
   ```

4. **Background Tasks**:
   ```python
   task_count = len(background_tasks)
   ```

---

## 🆘 Troubleshooting

### "Too many open files"
- Check: Are WebSocket connections being cleaned up?
- Check: Are database sessions being closed?
- Check: Are aiohttp sessions being closed?

### "Database connection pool exhausted"
- Check: Are all database operations using try/finally?
- Check: Are exceptions being handled properly?
- Check: Is rollback being called on errors?

### "Memory keeps growing"
- Check: Are collections bounded?
- Check: Are caches expiring old entries?
- Check: Are matplotlib figures being closed?
- Check: Are background tasks being cancelled?

### "Tasks still running after shutdown"
- Check: Are background tasks being tracked?
- Check: Is cleanup() being called?
- Check: Are tasks being cancelled and awaited?

---

## 📚 Additional Resources

- [asyncio Best Practices](https://docs.python.org/3/library/asyncio.html)
- [SQLAlchemy Session Management](https://docs.sqlalchemy.org/en/14/orm/session_basics.html)
- [aiohttp Client Reference](https://docs.aiohttp.org/en/stable/client_reference.html)
- [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)

---

**Last Updated**: 2024-11-06
**Status**: ✅ Production Ready
**Maintainer**: Alpha Evolve Team


