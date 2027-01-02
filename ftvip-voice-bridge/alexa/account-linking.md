# Alexa Account Linking — design (secret ke baghair)

- Alexa account linking OAuth 2.0 par chalta hai; authorization code grant
  recommended hai, PKCE bhi recommended hai.
- Authorization URI aur token URI dono HTTPS port 443 par honge, mobile-friendly
  login page ke sath. Login page apni domain par, brand saaf dikhe.
- Agar apna authorization server na ho to Login with Amazon (LWA) istemal ho
  sakta hai.
- Privacy policy aur terms of use ke valid links skill page par lazmi hain.
- FTVIP ke liye pehla version account linking ke baghair chalega: sirf status
  aur task-note, koi zaati maloomat nahi. Account linking tab on hoga jab
  Owner apni domain aur OAuth server manzoor kare.
- Koi client secret, token ya password is repo mein kabhi nahi rakha jayega;
  woh sirf secure vault / environment variables mein honge.
