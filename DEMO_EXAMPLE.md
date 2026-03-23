# FeatureFlow AI - Demo Example

## Example Project: E-Commerce Platform

### Existing Features (Indexed)
1. **User Authentication**
   - Login/Logout
   - Password Reset
   - OAuth Integration
   
2. **Product Catalog**
   - Product Listing
   - Search & Filter
   - Product Details
   
3. **Shopping Cart**
   - Add to Cart
   - Update Quantity
   - Remove Items

### New Feature Request: "Wishlist System"

**Sub-features:**
- Add to Wishlist
- Remove from Wishlist
- Share Wishlist
- Wishlist Notifications

### Expected Output

**Workflow Steps:**
1. Create Wishlist Model (DB)
2. Add Wishlist API Endpoints
3. Integrate with User Dashboard
4. Add UI Components
5. Implement Notification System
6. Write Tests

**UI Placement:**
- Primary: User Dashboard → My Account Section
- Secondary: Product Detail Page (Add to Wishlist button)

**Conflict Analysis:**
- ✅ Compatible with Shopping Cart
- ✅ Compatible with User Authentication
- ⚠️ Minor conflict with Notification System (resolution: extend existing notification service)

**API Design:**
- POST /api/v1/wishlist/add
- DELETE /api/v1/wishlist/remove/{id}
- GET /api/v1/wishlist/user/{userId}
- POST /api/v1/wishlist/share

**Database Schema:**
```sql
CREATE TABLE wishlists (
  id              UUID PRIMARY KEY,
  user_id         UUID REFERENCES users(id),
  product_id      UUID REFERENCES products(id),
  added_at        TIMESTAMP DEFAULT NOW(),
  notes           TEXT,
  is_public       BOOLEAN DEFAULT FALSE
);
```

### Flow Map Visualization

```
[User Auth] ←→ [Wishlist] ←→ [Product Catalog]
                    ↓
              [Notifications]
                    ↓
            [Shopping Cart]
```

## How to Use This Demo

1. Upload sample project files (user.py, product.py, cart.py)
2. Enter "Wishlist System" as feature name
3. Add the sub-features listed above
4. Click "Generate Feature Workflow"
5. View the complete analysis with conflict detection
6. Check the Flow Map to see visual relationships
