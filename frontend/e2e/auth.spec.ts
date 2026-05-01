import { test, expect, Page } from '@playwright/test';

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Clear localStorage before each test
    await page.context().clearCookies();
    await page.evaluate(() => localStorage.clear());
  });

  test('should redirect unauthenticated user to login', async ({ page }) => {
    await page.goto('/dashboard');
    await page.waitForURL('**/login', { timeout: 5000 });
    expect(page.url()).toContain('/login');
  });

  test('should display login page with email form', async ({ page }) => {
    await page.goto('/login');
    
    // Check for email input
    const emailInput = page.locator('input[type="email"]');
    await expect(emailInput).toBeVisible();
    
    // Check for submit button
    const submitButton = page.locator('button:has-text("Send Magic Link")');
    await expect(submitButton).toBeVisible();
  });

  test('should send magic link on valid email', async ({ page }) => {
    // Mock the API call
    await page.route('**/api/auth/magic-link', route => {
      route.abort('failed');
    });
    
    await page.goto('/login');
    
    const emailInput = page.locator('input[type="email"]');
    await emailInput.fill('lawyer@legal.com');
    
    const submitButton = page.locator('button:has-text("Send Magic Link")');
    await submitButton.click();
    
    // Should show success message or next step
    const successMessage = page.locator('text=/check.*email|link.*sent/i');
    await expect(successMessage).toBeVisible({ timeout: 3000 });
  });

  test('should reject invalid email', async ({ page }) => {
    await page.goto('/login');
    
    const emailInput = page.locator('input[type="email"]');
    await emailInput.fill('not-an-email');
    
    const submitButton = page.locator('button:has-text("Send Magic Link")');
    // Button should be disabled or form should have error
    
    // Try submit
    await submitButton.click({ force: true });
    
    // Should show error or not proceed
    await page.waitForTimeout(500);
    expect(page.url()).toContain('/login');
  });

  test('should validate magic link token', async ({ page }) => {
    // Mock magic link validation
    await page.route('**/api/auth/validate-magic-link', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          jwt: "test-jwt-token',
          email: "lawyer@legal.com'
        })
      });
    });
    
    // Simulate magic link click
    await page.goto('/verify?token=test-token-123');
    
    // Should be redirected to dashboard
    await page.waitForURL('**/dashboard', { timeout: 5000 });
    expect(page.url()).toContain('/dashboard');
    
    // JWT should be stored
    const jwt = await page.evaluate(() => localStorage.getItem('jwt'));
    expect(jwt).toBe('test-jwt-token');
  });

  test('should reject invalid magic link token', async ({ page }) => {
    // Mock invalid token response
    await page.route('**/api/auth/validate-magic-link', route => {
      route.continue({
        status: 401,
        body: JSON.stringify({ detail: "Invalid token' })
      });
    });
    
    await page.goto("/verify?token=invalid-token');
    
    // Should redirect back to login
    await page.waitForURL('**/login', { timeout: 5000 });
    
    // Should show error message
    const errorMessage = page.locator('text=/invalid|expired/i');
    await expect(errorMessage).toBeVisible();
  });

  test('should maintain session with valid JWT', async ({ page }) => {
    // Set JWT in localStorage
    await page.evaluate(() => {
      localStorage.setItem('jwt', 'valid-jwt-token');
    });
    
    // Mock protected endpoint
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({ documents: [] })
      });
    });
    
    // Should access dashboard directly
    await page.goto('/dashboard');
    await expect(page.locator('text=Dashboard')).toBeVisible({ timeout: 3000 });
  });

  test('should logout and clear session', async ({ page }) => {
    // Set JWT
    await page.evaluate(() => {
      localStorage.setItem('jwt', 'valid-jwt-token');
    });
    
    await page.goto('/dashboard');
    
    // Click logout button
    const logoutButton = page.locator('button:has-text("Logout")');
    await logoutButton.click();
    
    // JWT should be cleared
    const jwt = await page.evaluate(() => localStorage.getItem('jwt'));
    expect(jwt).toBeNull();
    
    // Should redirect to login
    await page.waitForURL('**/login', { timeout: 5000 });
  });
});
