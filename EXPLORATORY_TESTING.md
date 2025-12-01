# 🔧 Exploratory Testing: Breaking the API

## 🎯 Testing Objective

**Goal**: Intentionally break the API by triggering errors, specifically:
- **HTTP 500 Internal Server Error** — indicates a crash or unhandled server exception
- **HTTP 422 Unprocessable Entity** — validation failures
- **HTTP 404 Not Found** — resource doesn't exist

This activity simulates a **destructive tester's role**, aiming to uncover **hidden bugs or weak points** in the system.

---

## 🧠 Testing Mindset

Adopt a **"destructive" testing approach**:
- Think beyond normal (happy-path) inputs
- Focus on edge cases, malformed data, and invalid behavior
- Combine all previously learned concepts:
  - GET, PUT, DELETE request behaviors
  - Input validation
  - Authorization and access control
  - Dependency handling and consistency

---

## 🔍 Testing Methods

### 1. Use Both UI and Postman

**Postman**:
- Preferred for directly interacting with the API
- Ideal for sending custom/malformed requests
- Better control over headers, body, and parameters

**User Interface (UI)**:
- May reveal bugs, but distinguish UI issues from actual API issues
- Focus on API errors (not UI malfunctions)

---

## 💥 Strategies to Trigger 500 Errors

### 📧 1. Send Invalid Inputs

Try to break input validation:

#### Missing Required Fields
```bash
# Missing 'name' field
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"description":"Test","price":10.0,"category":"Test"}'
```

#### Incorrect Data Types
```bash
# String instead of number for price
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","description":"Test","price":"expensive","category":"Test"}'
```

#### Invalid JSON Formatting
```bash
# Malformed JSON
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","description":"Test","price":10.0,"category":"Test"'
```

#### Oversized Payloads
```bash
# Extremely long string
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"$(python -c 'print("A"*100000)')\",\"description\":\"Test\",\"price\":10.0,\"category\":\"Test\"}"
```

### 🔨 2. Break Business Logic

Violate known constraints:

#### Negative or Zero Prices
```bash
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Free Item","description":"Test","price":-10.0,"category":"Test"}'
```

#### Inconsistent or Contradictory Data
```bash
# Update with completely different category
curl -X PUT http://127.0.0.1:8000/products/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"","description":"","price":0.0,"category":""}'
```

### 🔒 3. Bypass Authorization

(Note: Current API has no auth, but this is what you'd test)

- Attempt actions without tokens
- Use invalid/expired tokens
- Try accessing resources not owned by the authenticated user

### 🔄 4. Exploit State or Flow Assumptions

#### Perform Operations in Unexpected Order
```bash
# Try to update a product that doesn't exist yet
curl -X PUT http://127.0.0.1:8000/products/99999 \
  -H "Content-Type: application/json" \
  -d '{"name":"Ghost Product","description":"Test","price":10.0,"category":"Test"}'
```

#### Reuse or Mutate Deleted Objects
```bash
# Delete a product
curl -X DELETE http://127.0.0.1:8000/products/1

# Try to get it again
curl http://127.0.0.1:8000/products/1

# Try to update it after deletion
curl -X PUT http://127.0.0.1:8000/products/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Zombie Product","description":"Test","price":10.0,"category":"Test"}'
```

#### Submit Repeated or Simultaneous Requests
```bash
# Run the same POST multiple times rapidly
for i in {1..10}; do
  curl -X POST http://127.0.0.1:8000/products \
    -H "Content-Type: application/json" \
    -d '{"name":"Duplicate","description":"Test","price":10.0,"category":"Test"}' &
done
```

### 🔢 5. Edge Cases with Query Parameters

```bash
# SQL injection attempt in category filter
curl "http://127.0.0.1:8000/products?category=Electronics';DROP TABLE products;--"

# Extremely large numbers
curl "http://127.0.0.1:8000/products?min_price=999999999999999999&max_price=-999999999999999999"

# Special characters
curl "http://127.0.0.1:8000/products?category=%00%01%02"

# Missing parameter values
curl "http://127.0.0.1:8000/products?category=&min_price="
```

---

## ⚠️ Important Error Handling Notes

### 500 Internal Server Error

- Indicates an **unhandled exception** in server logic
- API should ideally return more graceful error codes (e.g., 400, 403, 404)

### A Properly Built API Should:

1. **Handle invalid input gracefully**
   - Return 400 Bad Request or 422 Unprocessable Entity
   - Provide clear error messages

2. **Return user-friendly and informative error codes**, not crash
   - 400: Bad Request (malformed syntax)
   - 401: Unauthorized (missing/invalid auth)
   - 403: Forbidden (valid auth, insufficient permissions)
   - 404: Not Found (resource doesn't exist)
   - 422: Unprocessable Entity (validation failure)
   - 429: Too Many Requests (rate limiting)

---

## 🔧 When the Server Crashes

If the app becomes unresponsive (everything returns an error):

### Restart the app:

1. Open the terminal where the app is running
2. Press `Ctrl + C` to stop the server
3. Restart with the command:
   ```bash
   poetry run uvicorn main:app --reload
   ```

### Check the logs:
- Look at the terminal output for stack traces
- Identify which request caused the crash
- Document the exact payload and steps to reproduce

---

## 📋 Testing Checklist

Use this checklist for systematic exploration:

- [ ] **Missing required fields** in POST/PUT requests
- [ ] **Wrong data types** (string for number, etc.)
- [ ] **Invalid JSON** formatting
- [ ] **Oversized payloads** (extremely long strings)
- [ ] **Negative numbers** where positive expected
- [ ] **Zero values** for required fields
- [ ] **Empty strings** for text fields
- [ ] **Special characters** in all fields (quotes, slashes, null bytes)
- [ ] **SQL injection** patterns in filters
- [ ] **Non-existent IDs** (404 expected)
- [ ] **Invalid ID formats** (strings instead of integers)
- [ ] **Operations on deleted resources**
- [ ] **Concurrent requests** (race conditions)
- [ ] **Reversed min/max** in filters (min_price > max_price)
- [ ] **Extreme values** (very large/small numbers)
- [ ] **Unicode/emoji** in text fields
- [ ] **HTML/script tags** in text fields (XSS attempts)

---

## 🎯 Summary

**Your mission**: Expose weaknesses in the API by simulating real-world misuse or unexpected input.

**Key outcome**: Help identify areas where the application **fails to handle edge cases** and **crashes unexpectedly**.

**Remember**: A strong API should **fail safely**, not collapse under invalid conditions.

---

## 📊 Expected Results for This API

Our FastAPI implementation uses Pydantic validation, so:

✅ **Most invalid inputs will return 422** (Unprocessable Entity)
- Missing fields, wrong types, invalid JSON → 422

✅ **Non-existent resources return 404**
- GET/PUT/DELETE on missing product ID → 404

❌ **Potential 500 scenarios to explore:**
- Database connection issues
- Race conditions with concurrent updates
- Unexpected data type coercion edge cases
- Integer overflow in IDs or prices
- Null pointer exceptions in filter logic

---

## 🚀 Next Steps

1. Import the enhanced Postman collection
2. Run through the "Negative Tests" folder
3. Create your own variations
4. Document any crashes or unexpected behavior
5. Consider how the API could be improved to handle these cases better
