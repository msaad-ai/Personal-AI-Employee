#!/usr/bin/env node

/**
 * Test Email MCP Server
 * 
 * Usage:
 *   node test_email.js
 */

import { readFile } from 'fs/promises';
import { glob } from 'glob';

async function testSend() {
  try {
    // Find approved email files
    const files = await glob('Approved/*.md');
    
    if (files.length === 0) {
      console.log('❌ No approved emails found in Approved/ folder');
      console.log('\nMove an email from Needs_Action/Email/ to Approved/ first!');
      return;
    }

    console.log(`\n📧 Found ${files.length} approved email(s)\n`);

    // Send first approved email
    const filePath = files[0];
    console.log(`Sending: ${filePath}`);

    const response = await fetch('http://localhost:3000/send', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filePath }),
    });

    const result = await response.json();

    if (result.success) {
      console.log('\n✅ Email sent successfully!');
      console.log(`   Message ID: ${result.messageId}`);
      console.log(`   Thread ID: ${result.threadId}`);
    } else {
      console.log('\n❌ Failed to send email');
      console.log(`   Error: ${result.error}`);
    }

  } catch (error) {
    console.error('\n❌ Error:', error.message);
    console.log('\nMake sure Email MCP Server is running:');
    console.log('  node email_mcp_server.js');
  }
}

testSend();
