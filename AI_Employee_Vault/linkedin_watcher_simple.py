"""
Simple LinkedIn Watcher for AI Employee

Monitors scheduled LinkedIn posts and creates action files.
No Playwright dependency - uses simple file monitoring!
"""
import time
import logging
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher


class SimpleLinkedInWatcher(BaseWatcher):
    """Simple LinkedIn watcher - no Playwright needed!"""

    def __init__(self, vault_path: str, check_interval: int = 300):
        """
        Initialize the LinkedIn watcher.

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 5 minutes)
        """
        super().__init__(vault_path, check_interval)
        
        self.vault_path = Path(vault_path)
        self.social_media_path = self.vault_path / 'Social_Media' / 'LinkedIn'
        self.drafts_path = self.social_media_path / 'Drafts'
        self.scheduled_path = self.social_media_path / 'Scheduled'
        self.posted_path = self.social_media_path / 'Posted'
        self.needs_action_social = self.vault_path / 'Needs_Action' / 'Social'
        
        # Create directories
        for folder in [self.social_media_path, self.drafts_path, 
                       self.scheduled_path, self.posted_path, 
                       self.needs_action_social]:
            folder.mkdir(parents=True, exist_ok=True)
        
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
        
        self.logger.info(f"LinkedIn folders: {self.scheduled_path}")

    def check_for_updates(self) -> list:
        """Check for scheduled posts ready to publish."""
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
                        scheduled_str = line.split(':', 1)[1].strip()
                        try:
                            scheduled_time = datetime.fromisoformat(scheduled_str)
                            if scheduled_time <= now:
                                ready_posts.append(post_file)
                                self.logger.info(f"Post ready: {post_file.name}")
                        except:
                            # No scheduled time or invalid format - ready now
                            ready_posts.append(post_file)
                            self.logger.info(f"Post ready (no schedule): {post_file.name}")
                        break
            
            return ready_posts
            
        except Exception as e:
            self.logger.error(f'Error checking LinkedIn posts: {e}')
            return []

    def create_action_file(self, post_file: Path) -> Path:
        """Create an action file for posting to LinkedIn."""
        try:
            content = post_file.read_text(encoding='utf-8')
            
            # Parse frontmatter
            metadata = {}
            lines = content.split('\n')
            in_frontmatter = False
            content_start = 0
            
            for i, line in enumerate(lines):
                if line.strip() == '---':
                    if not in_frontmatter:
                        in_frontmatter = True
                        continue
                    else:
                        content_start = i + 1
                        break
                
                if in_frontmatter and ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip()] = value.strip()
            
            # Extract post content
            post_body = '\n'.join(lines[content_start:]).strip()
            
            # Create action file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            topic = metadata.get('topic', 'post')[:30]
            filename = f'LINKEDIN_{timestamp}_{topic}.md'
            
            action_file = self.needs_action_social / filename
            
            action_content = f"""---
type: social_media
platform: linkedin
post_id: {metadata.get('post_id', timestamp)}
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
- [ ] Post to LinkedIn (manual or auto)
- [ ] Verify post published successfully
- [ ] Archive to Posted folder

---

## Posting Instructions

**Option 1: Manual Post**
1. Copy the post content above
2. Go to LinkedIn.com
3. Paste and post
4. Move this file to `/Done/`

**Option 2: Auto-Post**
1. Move this file to `/Approved/`
2. Orchestrator will post automatically (if configured)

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


def run_linkedin_watcher(vault_path: str):
    """Run the LinkedIn watcher."""
    watcher = SimpleLinkedInWatcher(vault_path)
    
    print(f"Starting LinkedIn Watcher...")
    print(f"Monitoring: {watcher.scheduled_path}")
    print(f"Check interval: {watcher.check_interval} seconds")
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
