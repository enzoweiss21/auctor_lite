# Sample Files Update - 2 Unique Files Per Agent

## Summary

Updated sample files to provide **2 unique files per agent** (4 total) with **individual access buttons** for each file. No ZIP required to access samples - ZIP is now optional for downloading all files at once.

## Changes Made

### 1. Sample Files Structure

**Before**: 5 files total
- 3 onboarding files (onboarding_guide.txt, security_policy.txt, implementation_runbook.txt)
- 2 discovery files (customer_meeting_transcript_01.txt, discovery_notes_02.txt)

**After**: 4 files total (2 per agent)
- **Onboarding Agent**:
  - `onboarding_guide.txt` (2.1 KB) - Customer onboarding procedures
  - `security_policy.txt` (952 B) - Security & compliance policy
- **DiscoveryBot**:
  - `customer_meeting_transcript_01.txt` (786 B) - Acme Corp kickoff meeting
  - `discovery_notes_02.txt` (493 B) - Northwind discovery notes

### 2. Onboarding Agent UI (`/agent`)

**Before**:
- Single "Ingest 3 Sample Docs" button (bulk load)
- Generic example questions
- "Download ZIP" button

**After**:
- ✅ **Individual buttons**:
  - "Ingest Onboarding Guide" - loads onboarding_guide.txt
  - "Ingest Security Policy" - loads security_policy.txt
- ✅ **5 unique questions** specific to onboarding content:
  - "Who approves SSO configurations?"
  - "Where are SSO approvals tracked?"
  - "What is the average onboarding duration?"
  - "What are the supported SSO methods?"
  - "How long does tenant provisioning take?"
- ✅ "Download All Samples" ZIP link (optional)

### 3. DiscoveryBot UI (`/discovery`)

**Before**:
- "Paste Sample 1" and "Paste Sample 2" buttons
- Generic labels
- "Download ZIP" button

**After**:
- ✅ **Better labels**:
  - "Load Kickoff Meeting" (was "Paste Sample 1")
  - "Load Discovery Notes" (was "Paste Sample 2")
- ✅ "Download All Samples" ZIP link (optional)

### 4. ZIP File

**Before**: 
- `samples_pack.zip` with 5 files
- Required for accessing multiple samples

**After**:
- `samples_pack.zip` (3.1 KB) with 4 files
- **Optional** - only for downloading all files at once
- Each file accessible individually via buttons

## File Changes

### Files Modified
1. `apps/web/app/agent/page.tsx`
   - Changed SAMPLE_DOCS from array of URLs to array of objects with labels
   - Replaced bulk ingest function with individual ingest handler
   - Updated UI to show 2 individual buttons
   - Updated example questions to be onboarding-specific

2. `apps/web/app/discovery/page.tsx`
   - Updated sample labels from "Sample 1/2" to "Kickoff Meeting/Discovery Notes"
   - Changed button text from "Paste" to "Load"
   - Updated ZIP button label to "Download All Samples"

3. `README.md`
   - Updated sample files section to reflect 2 files per agent
   - Updated demo scripts with new button names
   - Clarified that ZIP is optional

### Files Deleted
1. `apps/web/public/samples/implementation_runbook.txt` - removed third onboarding file

### Files Updated
1. `apps/web/public/samples/samples_pack.zip` - recreated with 4 files instead of 5

## User Experience Improvements

### 1. Clarity
- ✅ Descriptive button labels ("Ingest Onboarding Guide" vs "Ingest 3 Sample Docs")
- ✅ Clear file names ("Kickoff Meeting" vs "Sample 1")
- ✅ Each agent has its own unique samples

### 2. Flexibility
- ✅ Users can load files individually
- ✅ No bulk loading required
- ✅ Faster testing (load one file at a time)
- ✅ Better understanding of what each sample contains

### 3. Consistency
- ✅ Both agents now use same button pattern
- ✅ Both have 2 files each
- ✅ Uniform "Download All Samples" label

## Testing

### Onboarding Agent Test
```bash
1. Open http://localhost:3000/agent
2. Click "Ingest Onboarding Guide"
3. Verify success message appears (~5 seconds)
4. Click "Ingest Security Policy"
5. Verify success message appears
6. Click any example question
7. Verify answer appears with citations
```

### DiscoveryBot Test
```bash
1. Open http://localhost:3000/discovery
2. Click "Load Kickoff Meeting"
3. Verify textarea populates with transcript
4. Click "Analyze Transcript"
5. Verify requirements/risks/questions extracted
6. Click "Copy JSON" or "Download JSON"
```

### ZIP Download Test
```bash
1. Go to either /agent or /discovery
2. Click "Download All Samples"
3. Verify samples_pack.zip downloads (3.1 KB)
4. Extract and verify 4 files are present
```

## Technical Details

### Button Implementation

**Onboarding Agent** (individual ingest):
```typescript
const handleIngestSample = async (url: string, label: string) => {
  setIngestingFile(label);
  setIngestStatus(`Ingesting ${label}...`);
  
  try {
    await ingestFromUrl(url);
    setIngestStatus(`✓ Successfully ingested ${label}!`);
  } catch (error) {
    setIngestStatus(`✗ Error: ${error.message}`);
  } finally {
    setIngestingFile(null);
  }
};
```

**DiscoveryBot** (individual load):
```typescript
const handleLoadSample = async (url: string, label: string) => {
  setLoadingSample(label);
  
  try {
    const sampleText = await fetchSampleText(url);
    setText(sampleText);
    setActiveTab("paste");
  } catch (err) {
    setError(`Failed to load ${label}`);
  } finally {
    setLoadingSample(null);
  }
};
```

### State Management

**Onboarding Agent**:
- `ingestingFile: string | null` - tracks which file is being ingested
- `ingestStatus: string` - displays success/error messages

**DiscoveryBot**:
- `loadingSample: string | null` - tracks which file is being loaded
- `error: string | null` - displays error messages

## Migration Notes

No breaking changes - existing functionality preserved:
- ✅ Manual upload still works on both pages
- ✅ ZIP download still available
- ✅ All API endpoints unchanged
- ✅ Sample file URLs remain the same (except removed file)

## Benefits

1. **Better UX**: Users understand what each sample contains
2. **Faster Testing**: Load individual files instead of all at once
3. **Clearer Intent**: Each agent has samples specific to its use case
4. **No Confusion**: Removed generic labels like "Sample 1"
5. **Optional ZIP**: ZIP now optional for download, not required for access
6. **Unique Questions**: Onboarding questions tailored to sample content

## File Size Comparison

| File | Size | Purpose |
|------|------|---------|
| `onboarding_guide.txt` | 2.1 KB | Onboarding procedures |
| `security_policy.txt` | 952 B | Security policy |
| `customer_meeting_transcript_01.txt` | 786 B | Meeting transcript |
| `discovery_notes_02.txt` | 493 B | Discovery notes |
| `samples_pack.zip` | 3.1 KB | All 4 files bundled |

**Total**: 4 text files (4.3 KB uncompressed) + 1 ZIP (3.1 KB compressed)

## Next Steps (Optional)

Potential future enhancements:
- Add more sample questions for DiscoveryBot
- Create additional sample files for different industries
- Add sample response caching for faster demos
- Create a "Load All Samples" button option for Onboarding Agent

## Conclusion

✅ **Completed**: All requirements met
- 2 unique files per agent (4 total)
- Individual access buttons (no ZIP required)
- Unique questions for Onboarding Agent
- Better labels and UX
- ZIP optional for download

The sample system is now more intuitive, flexible, and user-friendly!

