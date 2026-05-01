import { test, expect } from '@playwright/test';

test.describe('Dashboard and Pagination', () => {
  test.beforeEach(async ({ page }) => {
    // Setup: authenticate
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

  test('should display landing page', async ({ page }) => {
    await page.goto('/');
    
    // Check for main heading
    const heading = page.locator('h1');
    await expect(heading).toBeVisible();
    
    // Check for key sections
    const features = page.locator('text=/extract|analyze|review/i');
    await expect(features).toHaveCount(3);
  });

  test('should display call-to-action buttons', async ({ page }) => {
    await page.goto('/');
    
    // Check for primary CTA
    const ctaButton = page.locator('button:has-text(/get.*started|try.*demo|upload/i)');
    await expect(ctaButton).toBeVisible();
  });

  test('should navigate to dashboard from landing', async ({ page }) => {
    // Mock documents endpoint
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({ documents: [] })
      });
    });
    
    await page.goto('/');
    
    // Click CTA to go to dashboard
    const dashboardLink = page.locator('a:has-text(/dashboard|documents/i)').first();
    await dashboardLink.click();
    
    // Should be on dashboard
    await page.waitForURL('**/dashboard', { timeout: 5000 });
  });

  test('should display documents list', async ({ page }) => {
    // Mock documents list with multiple documents
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: [
            {
              id: "doc-1',
              filename: "contract-1.pdf',
              status: "DONE',
              created_at: "2024-05-01'
            },
            {
              id: "doc-2',
              filename: "contract-2.pdf',
              status: "PROCESSING',
              created_at: "2024-04-30'
            },
            {
              id: "doc-3',
              filename: "contract-3.pdf',
              status: "PENDING',
              created_at: "2024-04-29'
            }
          ]
        })
      });
    });
    
    await page.goto('/dashboard');
    
    // Should display all documents
    const doc1 = page.locator('text=contract-1.pdf');
    const doc2 = page.locator('text=contract-2.pdf');
    const doc3 = page.locator('text=contract-3.pdf');
    
    await expect(doc1).toBeVisible();
    await expect(doc2).toBeVisible();
    await expect(doc3).toBeVisible();
  });

  test('should display document status badges', async ({ page }) => {
    // Mock documents with different statuses
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: [
            {
              id: "doc-1',
              filename: "contract.pdf',
              status: "DONE'
            },
            {
              id: "doc-2',
              filename: "contract-2.pdf',
              status: "PROCESSING'
            }
          ]
        })
      });
    });
    
    await page.goto('/dashboard');
    
    // Should show status badges
    const doneStatus = page.locator('text=/done|completed/i').first();
    const processingStatus = page.locator('text=/processing|in progress/i').first();
    
    await expect(doneStatus).toBeVisible();
    await expect(processingStatus).toBeVisible();
  });

  test('should paginate documents list', async ({ page }) => {
    // Mock first page
    let pageNum = 1;
    await page.route('**/api/documents/list?page=**', async route => {
      const url = route.request().url();
      const pageParam = new URL(url).searchParams.get('page') || '1';
      pageNum = parseInt(pageParam);
      
      if (pageNum === 1) {
        route.continue({
          status: 200,
          body: JSON.stringify({
            documents: [
              { id: "doc-1', filename: "contract-1.pdf', status: "DONE' },
              { id: "doc-2', filename: "contract-2.pdf', status: "DONE' },
              { id: "doc-3', filename: "contract-3.pdf', status: "DONE' },
              { id: "doc-4', filename: "contract-4.pdf', status: "DONE' },
              { id: "doc-5', filename: "contract-5.pdf', status: "DONE' }
            ],
            total: 12,
            page: 1,
            pages: 3
          })
        });
      } else if (pageNum === 2) {
        route.continue({
          status: 200,
          body: JSON.stringify({
            documents: [
              { id: "doc-6', filename: "contract-6.pdf', status: "DONE' },
              { id: "doc-7', filename: "contract-7.pdf', status: "DONE' },
              { id: "doc-8', filename: "contract-8.pdf', status: "DONE' },
              { id: "doc-9', filename: "contract-9.pdf', status: "DONE' },
              { id: "doc-10', filename: "contract-10.pdf', status: "DONE' }
            ],
            total: 12,
            page: 2,
            pages: 3
          })
        });
      }
    });
    
    await page.goto('/dashboard');
    
    // First page should show doc-1 to doc-5
    const doc1 = page.locator('text=contract-1.pdf');
    await expect(doc1).toBeVisible();
    
    // Click next page
    const nextButton = page.locator('button:has-text("Next")');
    await nextButton.click();
    
    // Should show doc-6 to doc-10
    const doc6 = page.locator('text=contract-6.pdf');
    await expect(doc6).toBeVisible({ timeout: 3000 });
    
    // doc-1 should no longer be visible
    await expect(doc1).not.toBeVisible();
  });

  test('should display pagination info', async ({ page }) => {
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: Array.from({ length: 5 }, (_, i) => ({
            id: `doc-${i + 1}`,
            filename: `contract-${i + 1}.pdf`,
            status: "DONE'
          })),
          total: 12,
          page: 1,
          pages: 3
        })
      });
    });
    
    await page.goto("/dashboard');
    
    // Should show "Page 1 of 3" or similar
    const pageInfo = page.locator('text=/page.*1.*of.*3|showing.*1-5.*of.*12/i');
    await expect(pageInfo).toBeVisible();
  });

  test('should disable previous button on first page', async ({ page }) => {
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: [
            { id: "doc-1', filename: "contract-1.pdf', status: "DONE' }
          ],
          total: 1,
          page: 1,
          pages: 1
        })
      });
    });
    
    await page.goto("/dashboard');
    
    // Previous button should be disabled
    const prevButton = page.locator('button:has-text("Previous")');
    const isDisabled = await prevButton.isDisabled();
    expect(isDisabled).toBe(true);
  });

  test('should disable next button on last page', async ({ page }) => {
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: [
            { id: "doc-1', filename: "contract-1.pdf', status: "DONE' }
          ],
          total: 5,
          page: 3,
          pages: 3
        })
      });
    });
    
    await page.goto("/dashboard?page=3');
    
    // Next button should be disabled
    const nextButton = page.locator('button:has-text("Next")');
    const isDisabled = await nextButton.isDisabled();
    expect(isDisabled).toBe(true);
  });

  test('should handle empty documents list', async ({ page }) => {
    await page.route('**/api/documents/list', route => {
      route.continue({
        status: 200,
        body: JSON.stringify({
          documents: [],
          total: 0,
          page: 1,
          pages: 1
        })
      });
    });
    
    await page.goto('/dashboard');
    
    // Should show empty state message
    const emptyMessage = page.locator('text=/no.*documents|get.*started|upload/i');
    await expect(emptyMessage).toBeVisible();
    
    // Should show upload prompt
    const uploadPrompt = page.locator('text=/upload.*document|add.*document/i');
    await expect(uploadPrompt).toBeVisible();
  });

  test('should search documents by filename', async ({ page }) => {
    await page.route('**/api/documents/list**', route => {
      const url = new URL(route.request().url());
      const searchQuery = url.searchParams.get('search') || '';
      
      if (searchQuery.includes('nda')) {
        route.continue({
          status: 200,
          body: JSON.stringify({
            documents: [
              { id: "doc-1', filename: "nda-agreement.pdf', status: "DONE' }
            ]
          })
        });
      } else {
        route.continue({
          status: 200,
          body: JSON.stringify({
            documents: [
              { id: "doc-1', filename: "contract-1.pdf', status: "DONE' },
              { id: "doc-2', filename: "nda-agreement.pdf', status: "DONE' }
            ]
          })
        });
      }
    });
    
    await page.goto("/dashboard');
    
    // Type in search box
    const searchInput = page.locator('input[placeholder*="Search"]');
    await searchInput.fill('nda');
    
    // Should filter results
    const ndaDoc = page.locator('text=nda-agreement.pdf');
    await expect(ndaDoc).toBeVisible();
  });
});
