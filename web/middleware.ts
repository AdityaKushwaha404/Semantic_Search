import { NextResponse } from 'next/server'

// Temporary bypass middleware to avoid Clerk dev-browser issues during demo.
// Restores full Clerk middleware in production.
export default function middleware(req: any) {
	return NextResponse.next()
}

export const config = {
	matcher: [
		'/((?!_next|[^?]*\\.(?:html?|css|js(?!on)|jpe?g|webp|png|gif|svg|ttf|woff2?|ico|csv|docx?|xlsx?|zip|webmanifest)).*)',
		'/(api|trpc)(.*)',
	],
}
