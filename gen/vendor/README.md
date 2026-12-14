`anthropic-sdk.min.js` is the official Anthropic TypeScript SDK (`@anthropic-ai/sdk` 1.20.0, MIT licence)
bundled into one browser ES module for the opt-in auto-mark mode (`gen/automark.js`). Rebuild with:

    npm i @anthropic-ai/sdk esbuild
    echo "export { default } from '@anthropic-ai/sdk';" > entry.mjs
    npx esbuild entry.mjs --bundle --format=esm --platform=browser --minify --legal-comments=inline --outfile=anthropic-sdk.min.js
