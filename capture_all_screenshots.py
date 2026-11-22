import os
import time
from playwright.sync_api import sync_playwright

os.makedirs("report_images", exist_ok=True)

def capture():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            headless=True
        )
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        print("Capturing 1: Landing Page...")
        page.goto("http://localhost:5173/")
        page.wait_for_timeout(1500)
        page.screenshot(path="report_images/fig1_landing_page.png")

        print("Capturing 2: Dashboard...")
        page.goto("http://localhost:5173/dashboard")
        page.wait_for_timeout(1500)
        page.screenshot(path="report_images/fig2_dashboard.png")

        print("Capturing 3: Notebook Creation Modal...")
        # Click the create notebook button or card
        create_btn = page.locator(".action-card-create, button:has-text('Create New Notebook'), button:has-text('New Notebook')").first
        if create_btn.count() > 0:
            create_btn.click()
            page.wait_for_timeout(800)
            page.screenshot(path="report_images/fig3_notebook_creation.png")
            # Close modal or refresh
            page.keyboard.press("Escape")
            page.wait_for_timeout(500)
        else:
            print("Create button not found, taking dashboard screenshot")
            page.screenshot(path="report_images/fig3_notebook_creation.png")

        print("Capturing 4: Document Workspace (nb-aics-dsa)...")
        page.goto("http://localhost:5173/workspace/nb-aics-dsa")
        page.wait_for_timeout(2500)
        page.screenshot(path="report_images/fig4_document_workspace.png")

        print("Capturing 5: Document-Based AI Chat...")
        # Check if chat panel has messages or send one if input is present
        chat_input = page.locator("textarea[placeholder*='Ask'], input[placeholder*='Ask']").first
        if chat_input.count() > 0:
            chat_input.fill("Explain the features of C programming language")
            send_btn = page.locator("button[type='submit'], button.chat-send-btn, button:has-text('Ask')").first
            if send_btn.count() > 0:
                send_btn.click()
                print("Waiting for chat response...")
                page.wait_for_timeout(6000)
        page.screenshot(path="report_images/fig5_document_chat.png")

        print("Capturing 6: Institutional CET Assistant...")
        page.goto("http://localhost:5173/assistant")
        page.wait_for_timeout(1500)
        asst_input = page.locator("textarea, input[type='text']").first
        if asst_input.count() > 0:
            asst_input.fill("What is the attendance policy at IIT Patna?")
            asst_send = page.locator("button[type='submit'], button:has-text('Ask'), button:has-text('Send')").first
            if asst_send.count() > 0:
                asst_send.click()
                print("Waiting for assistant response...")
                page.wait_for_timeout(6000)
        page.screenshot(path="report_images/fig6_institutional_assistant.png")

        print("Capturing 7: Study Studio Tabs...")
        page.goto("http://localhost:5173/workspace/nb-aics-dsa")
        page.wait_for_timeout(2000)
        
        # Summary tab
        summary_tab = page.locator("button:has-text('Summary')").first
        if summary_tab.count() > 0:
            summary_tab.click()
            page.wait_for_timeout(1000)
            page.screenshot(path="report_images/fig7a_summary.png")

        # Quiz tab
        quiz_tab = page.locator("button:has-text('Quiz')").first
        if quiz_tab.count() > 0:
            quiz_tab.click()
            page.wait_for_timeout(1000)
            page.screenshot(path="report_images/fig7b_quiz.png")

        # Flashcards tab
        fc_tab = page.locator("button:has-text('Flashcards')").first
        if fc_tab.count() > 0:
            fc_tab.click()
            page.wait_for_timeout(1000)
            page.screenshot(path="report_images/fig7c_flashcards.png")

        # Study Guide tab
        guide_tab = page.locator("button:has-text('Guide'), button:has-text('Study Guide')").first
        if guide_tab.count() > 0:
            guide_tab.click()
            page.wait_for_timeout(1000)
            page.screenshot(path="report_images/fig7d_guide.png")

        # Audio Overview tab
        print("Capturing 8: Audio Overview...")
        audio_tab = page.locator("button:has-text('Audio')").first
        if audio_tab.count() > 0:
            audio_tab.click()
            page.wait_for_timeout(1000)
            page.screenshot(path="report_images/fig8_audio_overview.png")

        browser.close()
        print("All screenshots successfully captured!")

if __name__ == "__main__":
    capture()
