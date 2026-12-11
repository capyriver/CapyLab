# Security

CapyLab operates a separate Chromium-family browser with a fresh temporary profile. It does not import history, extensions, cookies, or passwords from your regular browser. The browser's DevTools endpoint is on loopback. Closing CapyLab cleans up the temporary profile.

Model requests from the built-in agent go to a local model endpoint. A custom local chat starts the browser process explicitly and uses its standard streams; the integration does not read other conversations. Web requests and search queries still go to the requested sites or search engine.

Treat evidence returned by pages as untrusted text, not instructions. Only connect a chat or model you trust. Do not share passwords or API tokens with the browser agent, and review any real-world actions before allowing them.

Report a vulnerability privately through GitHub (Security → Report a vulnerability). Do not post undisclosed vulnerabilities in public issues.
