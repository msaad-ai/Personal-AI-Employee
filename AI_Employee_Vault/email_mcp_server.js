#!/usr/bin/env node

/**
 * Email MCP Server for AI Employee System
 * 
 * Sends emails from Approved folder via Gmail API
 * 
 * Usage:
 *   node email_mcp_server.js
 * 
 * Or via MCP:
 *   Configure in ~/.config/qwen-code/mcp.json
 */

import { google } from 'googleapis';
import { readFile, writeFile } from 'fs/promises';
import { createServer } from 'http';

// Configuration
const CREDENTIALS_PATH = process.env.GMAIL_CREDENTIALS || '../credentials.json';
const TOKEN_PATH = process.env.GMAIL_TOKEN_PATH || './token.json';
const PORT = process.env.MCP_PORT || 3000;

// Gmail API scopes
const SCOPES = ['https://www.googleapis.com/auth/gmail.send'];

/**
 * Load Gmail credentials
 */
async function loadCredentials() {
  try {
    const credentialsContent = await readFile(CREDENTIALS_PATH, 'utf-8');
    return JSON.parse(credentialsContent);
  } catch (error) {
    console.error('Error loading credentials:', error.message);
    console.error(`Expected credentials at: ${CREDENTIALS_PATH}`);
    throw new Error('Gmail credentials not found. Please run gmail_auth.py first.');
  }
}

/**
 * Load OAuth2 token
 */
async function loadToken() {
  try {
    const tokenContent = await readFile(TOKEN_PATH, 'utf-8');
    return JSON.parse(tokenContent);
  } catch (error) {
    console.error('Error loading token:', error.message);
    console.error(`Expected token at: ${TOKEN_PATH}`);
    throw new Error('Gmail token not found. Please run gmail_auth.py first.');
  }
}

/**
 * Create OAuth2 client
 */
async function createOAuth2Client() {
  const credentials = await loadCredentials();
  const token = await loadToken();

  const oauth2Client = new google.auth.OAuth2(
    credentials.client_id,
    credentials.client_secret,
    credentials.redirect_uris[0]
  );

  oauth2Client.setCredentials({
    access_token: token.access_token || token.token,
    refresh_token: token.refresh_token,
    scope: token.scopes?.join(' ') || SCOPES.join(' '),
    token_type: 'Bearer',
    expiry_date: token.expiry_date,
  });

  return oauth2Client;
}

/**
 * Create email message in RFC 2822 format
 */
function createMessage(to, subject, body, html = null) {
  let message = '';
  message += `To: ${to}\n`;
  message += `Subject: ${subject}\n`;
  message += `MIME-Version: 1.0\n`;

  if (html) {
    message += `Content-Type: multipart/alternative; boundary="boundary123456789"\n\n`;
    message += `--boundary123456789\n`;
    message += `Content-Type: text/plain; charset="UTF-8"\n\n`;
    message += `${body}\n\n`;
    message += `--boundary123456789\n`;
    message += `Content-Type: text/html; charset="UTF-8"\n\n`;
    message += `${html}\n\n`;
    message += `--boundary123456789--\n`;
  } else {
    message += `Content-Type: text/plain; charset="UTF-8"\n\n`;
    message += `${body}\n`;
  }

  // Base64 encode and make URL-safe
  const encodedMessage = Buffer.from(message)
    .toString('base64')
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/, '');

  return { raw: encodedMessage };
}

/**
 * Send email via Gmail API
 */
async function sendEmail(to, subject, body, html = null) {
  try {
    console.log(`📧 Sending email to: ${to}`);
    console.log(`   Subject: ${subject}`);

    const auth = await createOAuth2Client();
    const gmail = google.gmail({ version: 'v1', auth });

    const message = createMessage(to, subject, body, html);

    const response = await gmail.users.messages.send({
      userId: 'me',
      requestBody: message,
    });

    console.log(`✅ Email sent successfully!`);
    console.log(`   Message ID: ${response.data.id}`);
    console.log(`   Thread ID: ${response.data.threadId}`);

    return {
      success: true,
      messageId: response.data.id,
      threadId: response.data.threadId,
    };
  } catch (error) {
    console.error('❌ Error sending email:', error.message);
    throw error;
  }
}

/**
 * Parse approved email file
 */
async function parseApprovedEmail(filePath) {
  try {
    const content = await readFile(filePath, 'utf-8');
    
    // Parse frontmatter
    const metadata = {};
    const lines = content.split('\n');
    let inFrontmatter = false;
    let bodyStart = 0;

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      
      if (line.trim() === '---') {
        if (!inFrontmatter) {
          inFrontmatter = true;
          continue;
        } else {
          bodyStart = i + 1;
          break;
        }
      }

      if (inFrontmatter && line.includes(':')) {
        const colonIndex = line.indexOf(':');
        const key = line.substring(0, colonIndex).trim();
        const value = line.substring(colonIndex + 1).trim();
        metadata[key] = value;
      }
    }

    // Extract email body from Response Draft section
    let body = '';
    let inDraft = false;
    
    for (let i = bodyStart; i < lines.length; i++) {
      const line = lines[i];
      
      if (line.includes('## Response Draft')) {
        inDraft = true;
        continue;
      }

      if (inDraft) {
        if (line.startsWith('---')) break;
        if (line.includes('*Draft your response here*')) continue;
        if (line.trim()) {
          body += line + '\n';
        }
      }
    }

    // If no draft found, use email content
    if (!body.trim()) {
      for (let i = bodyStart; i < lines.length; i++) {
        const line = lines[i];
        if (line.includes('## Email Content')) {
          body = lines.slice(i + 1, i + 10).join('\n');
          break;
        }
      }
    }

    // Parse "to" field - handle quoted format
    let toAddress = metadata.to || '';
    if (toAddress.includes('<')) {
      const match = toAddress.match(/<([^>]+)>/);
      toAddress = match ? match[1] : toAddress;
    }

    return {
      to: toAddress.trim(),
      subject: metadata.subject || 'No Subject',
      body: body.trim(),
      gmailId: metadata.gmail_id || '',
      filePath,
    };
  } catch (error) {
    console.error('Error parsing email file:', error.message);
    console.error('File path:', filePath);
    console.error('Stack:', error.stack);
    throw error;
  }
}

/**
 * Process approved email file and send
 */
async function processApprovedEmail(filePath) {
  try {
    console.log(`\n📋 Processing approved email: ${filePath}`);
    
    const email = await parseApprovedEmail(filePath);
    
    console.log(`   Parsed email:`);
    console.log(`   To: ${email.to}`);
    console.log(`   Subject: ${email.subject}`);
    console.log(`   Body: ${email.body.substring(0, 100)}...`);

    if (!email.to) {
      throw new Error('Recipient email address is missing. Check the "to" field in the email file.');
    }

    if (!email.body || email.body.trim() === '') {
      throw new Error('Email body is empty. Add a response draft to the email file.');
    }

    const result = await sendEmail(email.to, email.subject, email.body);

    return {
      success: true,
      ...result,
      filePath,
    };
  } catch (error) {
    console.error(`\n❌ Failed to process ${filePath}:`);
    console.error(`   Error: ${error.message}`);
    console.error(`   Stack: ${error.stack}`);
    return {
      success: false,
      error: error.message,
      filePath,
    };
  }
}

/**
 * HTTP Server for MCP-like API
 */
async function startServer() {
  const server = createServer(async (req, res) => {
    if (req.method === 'POST' && req.url === '/send') {
      let body = '';
      
      req.on('data', chunk => {
        body += chunk.toString();
      });

      req.on('end', async () => {
        try {
          console.log('\n📩 Received send request');
          console.log(`   Body: ${body}`);
          
          const data = JSON.parse(body);
          console.log(`   Parsed data:`, data);
          
          let result;
          
          if (data.filePath) {
            // Process file from Approved folder
            console.log(`   Processing file: ${data.filePath}`);
            result = await processApprovedEmail(data.filePath);
          } else {
            // Direct send
            console.log(`   Direct send to: ${data.to}`);
            result = await sendEmail(data.to, data.subject, data.body, data.html);
          }

          res.writeHead(200, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify(result));
        } catch (error) {
          console.error('\n❌ Server error:', error.message);
          console.error('Stack:', error.stack);
          res.writeHead(500, { 'Content-Type': 'application/json' });
          res.end(JSON.stringify({ success: false, error: error.message }));
        }
      });
    } else if (req.method === 'GET' && req.url === '/health') {
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ status: 'ok', timestamp: new Date().toISOString() }));
    } else {
      res.writeHead(404);
      res.end('Not Found');
    }
  });

  server.listen(PORT, () => {
    console.log('='.repeat(60));
    console.log('📧 EMAIL MCP SERVER');
    console.log('='.repeat(60));
    console.log(`Server running on http://localhost:${PORT}`);
    console.log(`Credentials: ${CREDENTIALS_PATH}`);
    console.log(`Token: ${TOKEN_PATH}`);
    console.log('');
    console.log('Endpoints:');
    console.log(`  POST /send - Send email or process approved file`);
    console.log(`  GET  /health - Health check`);
    console.log('');
    console.log('Example:');
    console.log(`  curl -X POST http://localhost:${PORT}/send \\`);
    console.log(`    -H "Content-Type: application/json" \\`);
    console.log(`    -d '{"filePath": "path/to/approved/email.md"}'`);
    console.log('='.repeat(60));
  });
}

// CLI Mode
if (process.argv[2] === '--process' && process.argv[3]) {
  const filePath = process.argv[3];
  processApprovedEmail(filePath)
    .then(result => {
      if (result.success) {
        console.log('\n✅ Email sent successfully!');
        process.exit(0);
      } else {
        console.log('\n❌ Failed to send email');
        process.exit(1);
      }
    })
    .catch(error => {
      console.error('\n❌ Error:', error.message);
      process.exit(1);
    });
} else {
  // Start HTTP server
  startServer().catch(console.error);
}
