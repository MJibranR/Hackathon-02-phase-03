// frontend/tests/e2e/chat.test.tsx
import { test, expect } from '@playwright/test';

// This E2E test assumes:
// 1. The frontend application is running at a known URL (e.g., http://localhost:3000)
// 2. The backend API is running and accessible.
// 3. Test users can be created/logged in for isolation.

test.describe('Chatbot End-to-End Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the chat page and ensure user is logged in
    // This part needs to be adapted based on actual authentication flow
    await page.goto('http://localhost:3000/login'); // Or a test specific login route
    // Assume successful login and redirection to dashboard or chat
    // await page.fill('input[name="email"]', 'test_e2e@example.com');
    // await page.fill('input[name="password"]', 'testpassword');
    // await page.click('button[type="submit"]');
    await page.goto('http://localhost:3000/chat');
    await expect(page).toHaveURL(/.*chat/);
    await expect(page.getByPlaceholder('Type your message...')).toBeVisible();
  });

  test('should allow user to add a task via natural language', async ({ page }) => {
    // Simulate typing a message
    await page.getByPlaceholder('Type your message...').fill('Add task to call mom');
    await page.getByRole('button', { name: /send/i }).click();

    // Expect the AI to respond
    await expect(page.getByText(/I've added 'Call mom' to your tasks/)).toBeVisible({ timeout: 10000 });

    // Optionally, verify the task appears in the traditional UI or backend directly
    // This would involve navigating to the tasks page or making a direct API call
  });

  test('should allow user to list tasks', async ({ page }) => {
    // Assuming a task "Buy groceries" was previously added or exists
    // Add task first if not guaranteed to exist for this test run
    await page.getByPlaceholder('Type your message...').fill('Add task to buy groceries');
    await page.getByRole('button', { name: /send/i }).click();
    await expect(page.getByText(/I've added 'Buy groceries' to your tasks/)).toBeVisible({ timeout: 10000 });
    
    await page.getByPlaceholder('Type your message...').fill('Show my tasks');
    await page.getByRole('button', { name: /send/i }).click();

    // Expect AI to list tasks, including "Buy groceries"
    await expect(page.getByText(/Here are your tasks:/)).toBeVisible({ timeout: 10000 });
    await expect(page.getByText(/Buy groceries/)).toBeVisible();
  });

  test('should handle invalid commands gracefully', async ({ page }) => {
    await page.getByPlaceholder('Type your message...').fill('asdfghjkl');
    await page.getByRole('button', { name: /send/i }).click();

    // Expect AI to ask for clarification
    await expect(page.getByText(/I'm sorry, I didn't understand that./i)).toBeVisible({ timeout: 10000 });
  });
});
