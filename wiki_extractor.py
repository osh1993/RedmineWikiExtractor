import os
import argparse
from redminelib import Redmine
import html2text
import textile

"""
Redmine Wiki 추출기

이 스크립트는 Redmine 인스턴스에 연결하여 특정 프로젝트의 모든 Wiki 페이지를 가져와서
Markdown 파일로 저장합니다. Textile 형식의 위키를 Markdown으로 변환하는 기능을 지원합니다.
"""

def convert_textile_to_markdown(content):
    """
    Textile 내용을 Markdown으로 변환합니다.
    
    Args:
        content (str): Textile 형식의 문자열.
        
    Returns:
        str: 변환된 Markdown 문자열.
    """
    try:
        html = textile.textile(content)
        h = html2text.HTML2Text()
        h.ignore_links = False
        return h.handle(html)
    except Exception as e:
        print(f"Conversion error: {e}")
        return content

def save_page(page, output_dir, convert=False):
    """
    Redmine Wiki 페이지를 파일로 저장합니다.
    
    Args:
        page (WikiPage): Redmine WikiPage 객체.
        output_dir (str): 파일을 저장할 디렉토리.
        convert (bool): Textile 내용을 Markdown으로 변환할지 여부.
    """
    title = page.title
    # 파일명 정리 (특수문자 제거)
    filename = "".join([c for c in title if c.isalpha() or c.isdigit() or c in (' ', '-', '_')]).rstrip()
    filepath = os.path.join(output_dir, f"{filename}.md")
    
    content = getattr(page, 'text', '')
    
    if convert:
        content = convert_textile_to_markdown(content)
        
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Saved: {filepath}")

def connect_redmine(url, key=None, username=None, password=None, requests_kwargs=None):
    """
    Connects to Redmine using API Key or Username/Password.
    """
    if requests_kwargs is None:
        requests_kwargs = {}
        
    if key:
        return Redmine(url, key=key, requests=requests_kwargs)
    elif username and password:
        return Redmine(url, username=username, password=password, requests=requests_kwargs)
    else:
        raise ValueError("API Key or Username/Password is required.")

def get_projects(redmine):
    """
    Returns a list of projects.
    """
    return redmine.project.all()

def get_wiki_pages(redmine, project_id):
    """
    Returns a list of wiki pages for a project.
    """
    return redmine.wiki_page.filter(project_id=project_id)

def run_extractor(url, key, project_id, output_dir, convert_textile=False, log_callback=print, username=None, password=None, selected_pages=None, verify_ssl=True):
    """
    Runs the wiki extraction process.
    
    Args:
        url (str): Redmine URL.
        key (str): Redmine API Key.
        project_id (str): Project ID or Identifier.
        output_dir (str): Output directory.
        convert_textile (bool): Whether to convert Textile to Markdown.
        log_callback (func): Function to handle log messages.
        username (str): Redmine Username.
        password (str): Redmine Password.
        selected_pages (list): List of page titles to download. If None, download all.
        verify_ssl (bool): Whether to verify SSL certificate.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    log_callback(f"Connecting to Redmine at {url}...")
    try:
        requests_kwargs = {'verify': verify_ssl}
        redmine = connect_redmine(url, key, username, password, requests_kwargs)
        project = redmine.project.get(project_id)
        log_callback(f"Connected to project: {project.name}")
        
        log_callback("Fetching wiki pages...")
        if selected_pages:
             # If specific pages are selected, we iterate over them. 
             # However, redmine.wiki_page.filter returns a ResourceSet.
             # We can just fetch individual pages if we have titles.
             wiki_pages = [{'title': title} for title in selected_pages]
        else:
            wiki_pages = redmine.wiki_page.filter(project_id=project_id)
        
        for page_info in wiki_pages:
            title = page_info['title'] if isinstance(page_info, dict) else page_info.title
            log_callback(f"Fetching page: {title}")
            # 텍스트를 얻기 위해 전체 페이지를 가져와야 함
            page = redmine.wiki_page.get(title, project_id=project_id)
            save_page(page, output_dir, convert_textile)
            
        log_callback("Done!")

    except Exception as e:
        log_callback(f"Error: {e}")

def main():
    """
    인자 파싱 및 Wiki 추출을 처리하는 메인 함수입니다.
    """
    parser = argparse.ArgumentParser(description='Redmine Wiki 페이지를 다운로드하고 Markdown으로 저장합니다.')
    parser.add_argument('--url', required=True, help='Redmine URL')
    parser.add_argument('--key', required=True, help='Redmine API Key')
    parser.add_argument('--project', required=True, help='Project ID or Identifier')
    parser.add_argument('--output', default='output', help='Output directory')
    parser.add_argument('--convert-textile', action='store_true', help='Convert Textile to Markdown')
    
    args = parser.parse_args()

    run_extractor(args.url, args.key, args.project, args.output, args.convert_textile)

if __name__ == "__main__":
    main()
