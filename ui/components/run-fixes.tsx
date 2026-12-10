'use client'

import { Shell } from '@/components/dialogs'
import { Album, title } from '@/lib/api'

export const isFixedAlbum = (album: Album | null | undefined) => album?.status === 'fixed'

export function RunFixesDialog({ album, running, onClose, onCancel, onConfirm }: {
	album: Album | null
	running: boolean
	onClose: () => void
	onCancel: () => void
	onConfirm: () => void
}) {
	if (!album) return null
	return (
		<Shell open onClose={onClose} onCancel={onCancel} title="Run fixes again?" wide="sm:max-w-[28rem]"
			save={onConfirm} saveLabel={running ? 'Running…' : 'Run fixes'} saveDisabled={running} danger={running}>
			<div className="space-y-2 text-sm">
				<p>
					<span className="font-medium">{title(album)}</span> already passes every required pipeline step
					({album.steps_done}/6 done).
				</p>
				<p className="text-slate-600">
					Run fixes again anyway? This recomputes dynamic range, ReplayGain, fingerprints, tags, lyrics and filenames —
					it may change nothing, rewrite tags, or fail.
				</p>
				<button type="button" className="sr-only" onClick={onCancel} aria-hidden="true" tabIndex={-1} />
			</div>
		</Shell>
	)
}

export function BatchRunDialog({ albums, running, onClose, onCancel, onConfirm }: {
	albums: Album[]
	running: boolean
	onClose: () => void
	onCancel: () => void
	onConfirm: () => void
}) {
	if (!albums.length) return null
	return (
		<Shell open onClose={onClose} onCancel={onCancel} title="Run fixes on fixed albums?" wide="sm:max-w-[32rem]"
			save={onConfirm} saveLabel={running ? 'Running…' : 'Run anyway'} saveDisabled={running} danger={running}>
			<div className="space-y-2 text-sm">
				<p>
					{albums.length} selected album{albums.length === 1 ? ' already passes' : 's already pass'} every required pipeline step:
				</p>
				<ul className="max-h-48 space-y-1 overflow-y-auto">
					{albums.map(a => (
						<li key={a.path} className="truncate font-medium">{title(a)}</li>
					))}
				</ul>
				<p className="text-slate-600">
					Run fixes on them anyway? This may change nothing, rewrite tags, or fail. Cancel excludes only these
					fixed albums; unfinished albums in the selection still run.
				</p>
				<button type="button" className="sr-only" onClick={onCancel} aria-hidden="true" tabIndex={-1} />
			</div>
		</Shell>
	)
}
