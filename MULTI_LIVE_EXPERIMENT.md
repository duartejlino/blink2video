# Multi Live — experimental proof of concept

This branch adds an opt-in WebRTC test for two distinct cameras, including paired cameras on the same Blink network. It is not a stable release. V3 adds a manual planar blend, not calibrated optical stitching.

## Test on a personal Windows PC

1. Download the Windows artifact from the successful "Multi Live experimental Windows build" Actions run. Extract to a separate folder. Do not overwrite the stable bundle or use a corporate PC.
2. Sign in using the normal local Blink login and finish initial settings. Keep automatic monitoring/download disabled, camera audio disabled and live protocol set to WebRTC. No credentials are needed in GitHub Actions.
3. Open the existing local page (normally http://127.0.0.1:8765/) and append `#multi-live` to its address after setup. Select Live.
4. Start camera A; wait for moving video, then start camera B. Confirm both keep updating for 60 seconds; stop A and confirm B still updates. Repeat with reversed order, then test Continuous live.
5. Remove the hash and reload to return to the original single-camera behavior. Close the experimental program when finished. Do not run the normal and experimental programs against the same storage simultaneously or use automatic update on the experimental build.

## Design and limits

- Existing authenticated WebRTC API, session-specific stop and existing per-camera browser state. No new remote access, no additional recording, no modifications to authentication or network exposure.
- Two different server-resolved camera identities only; a shared network ID is permitted in this opt-in experiment. Shared existing module semaphore and on-disk hub lock held until the last session ends, so ordinary commands remain excluded. The non-experimental path and MSE retain original behavior.
- Recording disabled in experimental mode. A third camera or duplicate camera is rejected. Server may still reject the second stream: the Blink cloud behavior has not been tested in this client.
- V3 provides dual view, a beta manually blended panorama, and fullscreen TV layout. The optical 180-degree angle is not verified; no geometric lens calibration or Alexa automation yet.
- Unit tests cover the admission gate only. Existing CI should be checked for regressions. Hardware tests must happen outside CI. No account data or camera images should be posted in this public repository.

## V3 display

After opening `#multi-live` in the browser, choose the left and right cameras, then Start both. Dual View keeps the original live players side by side. Panorama (beta) composites their video locally into a canvas; tune overlap, vertical position and right image scale, or Swap. Settings are saved in that browser. When either stream is not ready, the panorama displays a waiting message, not a stored snapshot. TV Mode expands the currently chosen view; Exit TV or Escape returns to the controls. Start both before entering TV Mode.

This is a manual blend with no lens distortion correction or calibrated field of view. Nearby objects may show parallax, and the two streams need not be frame-synchronized. Test desktop first; Amazon Silk compatibility and authorized LAN access are not validated. Do not expose the server to the Internet or weaken corporate network settings. Use a personal PC, disable automatic downloads, and keep account data out of GitHub.
