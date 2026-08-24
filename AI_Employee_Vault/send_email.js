#!/usr/bin/env node

/**
 * Simple Test - Send Approved Email
 */

import { readFile } from 'fs/promises';

async function sendApprovedEmail() {
  try {
    const filePath = 'Approved/EMAIL_20260320_033532_Greetings.md';
    
    console.log(`\n📧 Sending: ${filePath}\n`);
    
    const response = await fetch('http://localhost:3000/send', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filePath }),
    });
    
    const result = await response.json();
    
    if (result.success) {
      console.log('✅ Email sent successfully!');
      console.log(`   Message ID: ${result.messageId}`);
      console.log(`   Thread ID: ${result.threadId}`);
      console.log('\nCheck your Gmail Sent folder:');
      console.log('https://mail.google.com/mail/u/0/#sent\n');
    } else {
      console.log('❌ Failed to send email');
      console.log(`   Error: ${result.error}`);
      console.log('\nMake sure:');
      console.log('1. Response draft is added to the email file');
      console.log('2. MCP server is running (node email_mcp_server.js)');
    }
    
  } catch (error) {
    console.error('❌ Error:', error.message);
    console.log('\nMake sure Email MCP Server is running:');
    console.log('  node email_mcp_server.js');
  }
}

sendApprovedEmail();
