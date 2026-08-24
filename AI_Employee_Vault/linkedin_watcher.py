"""
LinkedIn Watcher for AI Employee System

Monitors scheduled LinkedIn posts and creates action files for posting.
Can also generate post content based on business goals and topics.

Note: LinkedIn doesn't have a public API for personal accounts.
This uses web automation with Playwright for posting.
"""
import os
import json
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

from base_watcher import BaseWatcher

# Load environment variables
load_dotenv()


class LinkedInWatcher(BaseWatcher):
    """Watcher for LinkedIn post scheduling and automation."""

    def __init__(self, vault_path: str, session_path: str = None):
        """
        Initialize the LinkedIn watcher.

        Args:
            vault_path: Path to the Obsidian vault
            session_path: Path to store browser session data
        """
        super().__init__(vault_path, check_interval=300)  # Check every 5 minutes
        
        self.vault_path = Path(vault_path)
        self.social_media_path = self.vault_path / 'Social_Media' / 'LinkedIn'
        self.drafts_path = self.social_media_path / 'Drafts'
        self.scheduled_path = self.social_media_path / 'Scheduled'
        self.posted_path = self.social_media_path / 'Posted'
        
        # Create directories
        self.social_media_path.mkdir(parents=True, exist_ok=True)
        self.drafts_path.mkdir(exist_ok=True)
        self.scheduled_path.mkdir(exist_ok=True)
        self.posted_path.mkdir(exist_ok=True)
        
        # Session path for browser
        self.session_path = Path(session_path) if session_path else self.vault_path / '.linkedin_session'
        self.session_path.mkdir(exist_ok=True)
        
        # LinkedIn credentials
        self.linkedin_email = os.getenv('LINKEDIN_EMAIL', '')
        self.linkedin_password = os.getenv('LINKEDIN_PASSWORD', '')
        
        # Track processed posts
        self.processed_posts = set()
        
        # Load cache
        self.cache_file = self.vault_path / '.linkedin_cache.pkl'
        if self.cache_file.exists():
            try:
                import pickle
                with open(self.cache_file, 'rb') as f:
                    self.processed_posts = pickle.load(f)
            except:
                pass

    def check_for_updates(self) -> list:
        """
        Check for scheduled posts ready to publish.

        Returns:
            List of post files ready to publish
        """
        try:
            scheduled_posts = list(self.scheduled_path.glob('*.md'))
            
            ready_posts = []
            now = datetime.now()
            
            for post_file in scheduled_posts:
                if post_file.name in self.processed_posts:
                    continue
                
                content = post_file.read_text(encoding='utf-8')
                
                # Parse scheduled time from frontmatter
                for line in content.split('\n'):
                    if line.startswith('scheduled_time:'):
                        scheduled_str = line.split(':')[1].strip()
                        try:
                            scheduled_time = datetime.fromisoformat(scheduled_str)
                            if scheduled_time <= now:
                                ready_posts.append(post_file)
                        except:
                            pass
                break
            
            return ready_posts
            
        except Exception as e:
            self.logger.error(f'Error checking LinkedIn posts: {e}')
            return []

    def create_action_file(self, post_file: Path) -> Path:
        """
        Create an action file for posting to LinkedIn.

        Args:
            post_file: Path to the scheduled post file

        Returns:
            Path to created action file in Needs_Action
        """
        try:
            content = post_file.read_text(encoding='utf-8')
            
            # Parse frontmatter
            metadata = {}
            post_content = content
            in_frontmatter = False
            
            for line in content.split('\n'):
                if line.strip() == '---':
                    if not in_frontmatter:
                        in_frontmatter = True
                        continue
                    else:
                        in_frontmatter = False
                        continue
                
                if in_frontmatter and ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()
            
            # Extract post content (after frontmatter)
            lines = content.split('\n')
            content_start = 0
            for i, line in enumerate(lines):
                if line.strip() == '---' and i > 0:
                    content_start = i + 1
                    break
            
            post_body = '\n'.join(lines[content_start:]).strip()
            
            # Create action file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'LINKEDIN_{timestamp}_{metadata.get("topic", "post")[:30]}.md'
            
            action_file = self.needs_action / 'Social' / filename
            action_file.parent.mkdir(exist_ok=True)
            
            action_content = f"""---
type: social_media
platform: linkedin
post_id: {metadata.get('post_id', 'N/A')}
topic: {metadata.get('topic', 'General')}
scheduled_time: {metadata.get('scheduled_time', 'N/A')}
priority: medium
status: ready_to_post
created: {datetime.now().isoformat()}
---

## LinkedIn Post Ready to Publish

**Topic**: {metadata.get('topic', 'General')}
**Scheduled Time**: {metadata.get('scheduled_time', 'Never')}
**Post Type**: {metadata.get('post_type', 'Standard')}

---

## Post Content

{post_body}

---

## Hashtags

{metadata.get('hashtags', 'None')}

---

## Suggested Actions

- [ ] Review post content
- [ ] Check for typos and formatting
- [ ] Verify hashtags are relevant
- [ ] Approve for posting (move to /Approved/)
- [ ] Post to LinkedIn
- [ ] Verify post published successfully
- [ ] Archive to Posted folder

---

## Posting Instructions

1. Move this file to `/Approved/` to authorize posting
2. The orchestrator will post using LinkedIn automation
3. Post will be verified and archived

**OR**

1. Copy the post content above
2. Manually paste into LinkedIn
3. Move this file to `/Done/`

---

## Engagement Tracking

*Fill in after posting:*

- Impressions: ___
- Likes: ___
- Comments: ___
- Shares: ___
- Connection Requests: ___

---
*Created by LinkedIn Watcher*
"""
            
            action_file.write_text(action_content, encoding='utf-8')
            
            self.processed_posts.add(post_file.name)
            
            # Save cache
            import pickle
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.processed_posts, f)
            
            self.logger.info(f'Created LinkedIn action file: {filename}')
            
            return action_file
            
        except Exception as e:
            self.logger.error(f'Error creating LinkedIn action file: {e}')
            raise

    def post_to_linkedin(self, content: str, email: str, password: str) -> bool:
        """
        Post content to LinkedIn using web automation.

        Args:
            content: Post content to publish
            email: LinkedIn email
            password: LinkedIn password

        Returns:
            True if successful, False otherwise
        """
        try:
            with sync_playwright() as p:
                # Launch browser
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=['--no-sandbox', '--disable-setuid-sandbox']
                )
                
                page = browser.pages[0]
                
                # Go to LinkedIn
                page.goto('https://www.linkedin.com/login', timeout=30000)
                
                # Login
                try:
                    page.fill('#username', email)
                    page.fill('#password', password)
                    page.click('button[type="submit"]')
                    page.wait_for_load_state('networkidle', timeout=30000)
                except PlaywrightTimeout:
                    self.logger.warning('Login timeout - may already be logged in')
                
                # Go to create post page
                page.goto('https://www.linkedin.com/feed/', timeout=30000)
                
                # Wait for post editor
                try:
                    page.wait_for_selector('[aria-label="Start a post"]', timeout=10000)
                    page.click('[aria-label="Start a post"]')
                    
                    # Wait for text editor
                    page.wait_for_selector('[role="textbox"]', timeout=10000)
                    
                    # Type post content (truncate if too long)
                    max_length = 3000
                    if len(content) > max_length:
                        content = content[:max_length] + '...'
                    
                    # Clear and fill
                    textbox = page.locator('[role="textbox"]').first
                    textbox.fill('')
                    textbox.fill(content)
                    
                    # Post
                    post_button = page.locator('button:has-text("Post")').first
                    post_button.click()
                    
                    # Wait for confirmation
                    page.wait_for_timeout(5000)
                    
                    self.logger.info('Post published successfully!')
                    return True
                    
                except PlaywrightTimeout as e:
                    self.logger.error(f'Error finding post elements: {e}')
                    return False
                
                finally:
                    browser.close()
                    
        except Exception as e:
            self.logger.error(f'Error posting to LinkedIn: {e}')
            return False

    def create_scheduled_post(self, topic: str, content: str, scheduled_time: datetime = None) -> Path:
        """
        Create a scheduled LinkedIn post.

        Args:
            topic: Post topic/theme
            content: Post content
            scheduled_time: When to post (default: next business day 9 AM)

        Returns:
            Path to created post file
        """
        if scheduled_time is None:
            # Default to next business day at 9 AM
            scheduled_time = datetime.now() + timedelta(days=1)
            scheduled_time = scheduled_time.replace(hour=9, minute=0, second=0)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'POST_{timestamp}_{topic[:30]}.md'
        
        post_file = self.scheduled_path / filename
        
        # Generate hashtags based on topic
        hashtags = self._generate_hashtags(topic)
        
        content_md = f"""---
type: linkedin_post
post_id: {timestamp}
topic: {topic}
post_type: Standard
scheduled_time: {scheduled_time.isoformat()}
status: scheduled
hashtags: {hashtags}
created: {datetime.now().isoformat()}
---

## Post Content

{content}

---

## Hashtags

{hashtags}

---

## Posting Guidelines

- Post at scheduled time: {scheduled_time.strftime('%Y-%m-%d %H:%M')}
- Engage with comments within 24 hours
- Track engagement metrics

---
*Created by LinkedIn Watcher*
"""
        
        post_file.write_text(content_md, encoding='utf-8')
        self.logger.info(f'Created scheduled post: {filename}')
        
        return post_file

    def _generate_hashtags(self, topic: str) -> str:
        """Generate relevant hashtags based on topic."""
        topic_lower = topic.lower()
        
        hashtag_map = {
            'ai': '#ArtificialIntelligence #AI #MachineLearning #Technology #Innovation',
            'automation': '#Automation #Productivity #Efficiency #Technology #Business',
            'business': '#Business #Entrepreneurship #Leadership #Strategy #Growth',
            'marketing': '#Marketing #DigitalMarketing #SocialMedia #Content #Brand',
            'technology': '#Technology #Tech #Innovation #Digital #Future',
            'career': '#Career #ProfessionalDevelopment #Jobs #Networking #Success',
            'linkedin': '#LinkedIn #Networking #Professional #Career #Business',
        }
        
        for key, tags in hashtag_map.items():
            if key in topic_lower:
                return tags
        
        # Default hashtags
        return '#Business #Professional #Update #Network #Growth'


def run_linkedin_watcher(vault_path: str):
    """
    Run the LinkedIn watcher.

    Args:
        vault_path: Path to the Obsidian vault
    """
    watcher = LinkedInWatcher(vault_path)
    
    print(f"Starting LinkedIn Watcher...")
    print(f"Monitoring scheduled posts every 5 minutes")
    print(f"Press Ctrl+C to stop")
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nLinkedIn Watcher stopped by user")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = Path(__file__).parent
    
    run_linkedin_watcher(str(vault_path))
