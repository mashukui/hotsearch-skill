import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

export const name = 'dsh-hotsearch'
export const inject = ['skills']

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)))
const SKILL_PATH = join(ROOT, 'SKILL.md')

function parseSkillFile(raw) {
  const match = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?/.exec(raw)
  const meta = match ? match[1] : ''
  const content = (match ? raw.slice(match[0].length) : raw).trimStart()
  const descriptionMatch = /^description:\s*(.+)$/m.exec(meta)
  const description = descriptionMatch ? descriptionMatch[1].trim() : ''
  return { content, description }
}

export function apply(ctx) {
  let raw
  try {
    raw = readFileSync(SKILL_PATH, 'utf8')
  } catch (error) {
    console.warn('[dsh-hotsearch] cannot read ' + SKILL_PATH + ': ' + error.message)
    return
  }
  const { content, description } = parseSkillFile(raw)
  if (!content || !description) {
    console.warn('[dsh-hotsearch] SKILL.md is missing content or description')
    return
  }
  ctx.effect(() => ctx.skills.register({
    name: 'hotsearch',
    description,
    content,
    resourceBase: { kind: 'directory', path: ROOT },
  }))
}
