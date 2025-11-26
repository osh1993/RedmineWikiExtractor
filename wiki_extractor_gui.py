import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import wiki_extractor
from browser_controller import BrowserController
import os

class WikiExtractorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Redmine Wiki Extractor (Browser Mode)")
        self.root.geometry("600x500")

        self.browser = BrowserController()
        self.create_widgets()

    def create_widgets(self):
        # --- Connection Section ---
        conn_frame = tk.LabelFrame(self.root, text="Browser Control", padx=10, pady=10)
        conn_frame.pack(fill='x', padx=10, pady=5)

        tk.Label(conn_frame, text="Redmine URL:").grid(row=0, column=0, sticky='w')
        self.url_entry = tk.Entry(conn_frame, width=40)
        self.url_entry.grid(row=0, column=1, padx=5, pady=2)
        
        # Default URL if empty
        self.url_entry.insert(0, "http://www.hrdx.kr:8000")

        self.launch_btn = tk.Button(conn_frame, text="Launch Browser", command=self.launch_browser)
        self.launch_btn.grid(row=1, column=1, sticky='e', pady=5)

        # --- Action Section ---
        action_frame = tk.LabelFrame(self.root, text="Actions", padx=10, pady=10)
        action_frame.pack(fill='x', padx=10, pady=5)

        tk.Label(action_frame, text="Output Directory:").pack(anchor='w')
        self.output_entry = tk.Entry(action_frame)
        self.output_entry.pack(side='left', fill='x', expand=True)
        self.output_entry.insert(0, "output")
        tk.Button(action_frame, text="Browse", command=self.browse_output).pack(side='left', padx=5)

        self.convert_var = tk.BooleanVar()
        tk.Checkbutton(action_frame, text="Convert Textile", variable=self.convert_var).pack(side='left', padx=10)

        # Buttons
        btn_frame = tk.Frame(self.root, padx=10, pady=10)
        btn_frame.pack(fill='x')

        self.download_current_btn = tk.Button(btn_frame, text="Download Current Page", command=self.download_current, bg="#2196F3", fg="white", font=("Arial", 10, "bold"))
        self.download_current_btn.pack(fill='x', pady=2)

        self.download_linked_btn = tk.Button(btn_frame, text="Download All Linked Pages", command=self.download_linked, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.download_linked_btn.pack(fill='x', pady=2)
        
        self.exit_btn = tk.Button(btn_frame, text="Exit", command=self.on_close, bg="#f44336", fg="white", font=("Arial", 10, "bold"))
        self.exit_btn.pack(fill='x', pady=(10, 0))

        # --- Log Section ---
        self.log_text = tk.Text(self.root, height=10, state='disabled')
        self.log_text.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def log(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')

    def browse_output(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, directory)

    def launch_browser(self):
        url = self.url_entry.get()
        if not url:
            messagebox.showerror("Error", "URL is required.")
            return

        self.log(f"Launching browser at {url}...")
        try:
            self.browser.launch_browser(url)
            self.log("Browser launched. Please log in and navigate to the desired page.")
        except Exception as e:
            self.log(f"Error launching browser: {e}")
            messagebox.showerror("Error", str(e))

    def download_current(self):
        try:
            content = self.browser.get_page_content()
            title = self.browser.get_title()
            url = self.browser.get_current_url()
            
            self.log(f"Downloading: {title}")
            self.save_page(title, content, url)
            self.log("Done.")
        except Exception as e:
            self.log(f"Error: {e}")
            messagebox.showerror("Error", str(e))

    def download_linked(self):
        # This is a bit more complex, might need a thread
        thread = threading.Thread(target=self.download_linked_thread)
        thread.start()

    def download_linked_thread(self):
        try:
            base_url = self.url_entry.get()
            # Initial links from current page
            initial_links = self.browser.get_wiki_links(base_url)
            
            queue = [link['url'] for link in initial_links]
            visited = set()
            # Add current page to visited to avoid re-downloading if linked back
            current_url = self.browser.get_current_url()
            visited.add(current_url)
            
            self.root.after(0, lambda: self.log(f"Found {len(queue)} initial linked pages. Starting recursive download..."))
            
            while queue:
                url = queue.pop(0)
                if url in visited:
                    continue
                
                visited.add(url)
                self.root.after(0, lambda u=url: self.log(f"Processing: {u}"))
                
                # Navigate to link
                self.browser.driver.get(url)
                import time
                time.sleep(1) # Wait for load
                
                # Get content and save
                content = self.browser.get_page_content()
                title = self.browser.get_title()
                self.save_page(title, content, url)
                
                # Find new links in this page and add to queue
                new_links = self.browser.get_wiki_links(base_url)
                for link in new_links:
                    if link['url'] not in visited and link['url'] not in queue:
                        queue.append(link['url'])
            
            self.root.after(0, lambda: self.log(f"All linked pages downloaded. Total unique pages: {len(visited)}"))
            self.root.after(0, lambda: messagebox.showinfo("Success", "Download Complete"))
            
        except Exception as e:
            self.root.after(0, lambda: self.log(f"Error: {e}"))

    def save_page(self, title, content, url):
        output_dir = self.output_entry.get()
        convert = self.convert_var.get()
        
        import html2text
        import re
        from bs4 import BeautifulSoup
        
        # Sanitize filename
        safe_title = re.sub(r'[\\/*?:"<>|]', "", title)
        filename = f"{safe_title}.md"
        filepath = os.path.join(output_dir, filename)
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        soup = BeautifulSoup(content, 'html.parser')
        
        # Target main content
        main_content = soup.find('div', {'class': 'wiki'})
        if not main_content:
            main_content = soup.find('div', {'id': 'content'})
        
        if main_content:
            # Remove unwanted elements
            for selector in ['.contextual', '.other-formats', '#wiki_add_attachment', '.attachments']:
                for tag in main_content.select(selector):
                    tag.decompose()
            html_content = str(main_content)
        else:
            html_content = content
        
        h = html2text.HTML2Text()
        h.ignore_links = False
        markdown_content = h.handle(html_content)
        
        # Add metadata
        final_content = f"# {title}\n\nURL: {url}\n\n{markdown_content}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(final_content)

    def on_close(self):
        if self.browser:
            self.browser.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = WikiExtractorGUI(root)
    root.mainloop()
