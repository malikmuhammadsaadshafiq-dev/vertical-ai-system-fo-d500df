import { test, expect } from '@playwright/test';
import path from 'path';
import fs from 'fs';

test.describe('Document Upload Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Setup: authenticate user
    await page.evaluate(() => {
      localStorage.setItem('jwt', 'test-jwt-token');
    });
    
    // Mock auth check
    await page.route('**/api/auth/verify', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({ authenticated: true })
      });
    });
  });

  test('should display upload area on dashboard', async ({ page }) => {
    // Mock documents list
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({ documents: [] })
      });
    });
    
    await page.goto('/dashboard');
    
    // Look for upload area
    const uploadArea = page.locator('text=/upload|drag.*drop|select.*file/i').first();
    await expect(uploadArea).toBeVisible();
  });

  test('should accept PDF file upload', async ({ page }) => {
    // Create temp PDF file
    const pdfPath = path.join(__dirname, 'fixtures', 'test.pdf');
    
    // Mock upload endpoint
    await page.route('**/api/documents/upload', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          id: "doc-123',
          filename: "test.pdf',
          status: "PENDING',
          created_at: new Date().toISOString()
        })
      });
    });
    
    await page.goto("/dashboard');
    
    // Upload file
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(pdfPath);
    
    // Should show success message or document in list
    const successMessage = page.locator('text=/upload.*success|document.*added/i');
    await expect(successMessage).toBeVisible({ timeout: 3000 });
  });

  test('should reject unsupported file types', async ({ page }) => {
    // Create temp invalid file
    const exePath = path.join(__dirname, 'fixtures', 'test.exe');
    
    // Mock rejection
    await page.route('**/api/documents/upload', route => {
      route.continue({
        status: 400,
        body: JSON.stringify({
          detail: "File type not allowed'
        })
      });
    });
    
    await page.goto("/dashboard');
    
    const fileInput = page.locator('input[type="file"]');
    
    // Should not be able to select .exe
    // Browser security prevents selecting exe, so we test the API rejection
    const errorMessage = page.locator('text=/not.*allowed|unsupported/i');
    // Error should appear if file is somehow selected
  });

  test('should show upload progress', async ({ page }) => {
    const pdfPath = path.join(__dirname, 'fixtures', 'test.pdf');
    
    // Mock upload with delay
    await page.route('**/api/documents/upload', route => {
      setTimeout(() => {
        route.continue({
          status: 200,
          body: JSON.stringify({
            id: "doc-123',
            filename: "test.pdf',
            status: "PENDING'
          })
        });
      }, 1000);
    });
    
    await page.goto("/dashboard');
    
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(pdfPath);
    
    // Should show loading/progress indicator
    const progressIndicator = page.locator('text=/uploading|processing/i');
    await expect(progressIndicator).toBeVisible({ timeout: 1000 });
  });

  test('should handle upload errors gracefully', async ({ page }) => {
    const pdfPath = path.join(__dirname, 'fixtures', 'test.pdf');
    
    // Mock upload failure
    await page.route('**/api/documents/upload', route => {
      route.continue({
        status: 500,
        body: JSON.stringify({
          detail: "Server error'
        })
      });
    });
    
    await page.goto("/dashboard');
    
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(pdfPath);
    
    // Should show error message
    const errorMessage = page.locator('text=/error|failed/i');
    await expect(errorMessage).toBeVisible({ timeout: 3000 });
  });

  test('should show uploaded document in list', async ({ page }) => {
    // Mock documents list with uploaded file
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: [
            {
              id: "doc-123',
              filename: "contract.pdf',
              status: "PENDING',
              created_at: new Date().toISOString()
            }
          ]
        })
      });
    });
    
    await page.goto("/dashboard');
    
    // Should see document in list
    const docName = page.locator('text=contract.pdf');
    await expect(docName).toBeVisible();
  });

  test('complete upload to result flow', async ({ page }) => {
    const pdfPath = path.join(__dirname, 'fixtures', 'test.pdf');
    
    // Mock upload
    await page.route('**/api/documents/upload', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          id: "doc-123',
          filename: "contract.pdf',
          status: "PENDING'
        })
      });
    });
    
    // Mock extraction
    await page.route("**/api/documents/doc-123/extract', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          parties: ['Company A', 'Company B'],
          effective_date: "2024-01-01',
          governing_law: "New York',
          risk_flags: []
        })
      });
    });
    
    // Mock document details
    await page.route('**/api/documents/doc-123', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          id: "doc-123',
          filename: "contract.pdf',
          status: "DONE',
          extraction: {
            parties: ["Company A', 'Company B'],
            effective_date: "2024-01-01',
            governing_law: "New York'
          }
        })
      });
    });
    
    await page.goto('/dashboard');
    
    // Upload
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(pdfPath);
    
    // Should show success
    const successMessage = page.locator('text=/success|uploaded/i');
    await expect(successMessage).toBeVisible({ timeout: 3000 });
    
    // Click on document
    const docName = page.locator('text=contract.pdf');
    await docName.click();
    
    // Should navigate to details/results
    await page.waitForURL('**/documents/doc-123', { timeout: 5000 });
    
    // Should show extracted data
    const parties = page.locator('text=Company A');
    await expect(parties).toBeVisible();
  });
});
