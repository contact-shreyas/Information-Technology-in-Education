-- CreateTable Policy
CREATE TABLE "Policy" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "policyId" TEXT NOT NULL UNIQUE,
    "institution" TEXT NOT NULL,
    "courseId" TEXT NOT NULL,
    "term" TEXT NOT NULL,
    "version" TEXT NOT NULL,
    "author" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "description" TEXT,
    "conflictStrategy" TEXT NOT NULL DEFAULT 'deny_wins',
    "rulesJson" JSONB NOT NULL,
    "regoRules" TEXT,
    "compiledAt" TIMESTAMP(3)
);

-- CreateTable AIUseLog
CREATE TABLE "AIUseLog" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "studentIdHash" TEXT NOT NULL,
    "courseId" TEXT NOT NULL,
    "assessmentId" TEXT NOT NULL,
    "assessmentType" TEXT NOT NULL,
    "aiUsed" BOOLEAN NOT NULL,
    "aiToolCategory" TEXT,
    "disclosureTextHash" TEXT,
    "loggingLevel" TEXT NOT NULL DEFAULT 'standard',
    "loggedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "binnedHour" TIMESTAMP(3) NOT NULL,
    "aggregatedAt" TIMESTAMP(3)
);

-- CreateTable AIUseAggregate
CREATE TABLE "AIUseAggregate" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "courseId" TEXT NOT NULL,
    "assessmentId" TEXT NOT NULL,
    "aiUsedCount" INTEGER NOT NULL DEFAULT 0,
    "aiNotUsedCount" INTEGER NOT NULL DEFAULT 0,
    "disclosedCount" INTEGER NOT NULL DEFAULT 0,
    "hiddenDueToThreshold" BOOLEAN NOT NULL DEFAULT false,
    "aggregationThreshold" INTEGER NOT NULL DEFAULT 5,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "aggregationVersion" TEXT NOT NULL DEFAULT 'v1'
);

-- CreateTable PolicyDecisionTrace
CREATE TABLE "PolicyDecisionTrace" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "policyId" TEXT NOT NULL,
    "contextJson" JSONB NOT NULL,
    "decision" TEXT NOT NULL,
    "confidence" DOUBLE PRECISION NOT NULL,
    "matchedRulesJson" JSONB NOT NULL,
    "conflictDetected" BOOLEAN NOT NULL DEFAULT false,
    "conflictDetailsJson" JSONB,
    "evaluatedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- CreateTable Configuration
CREATE TABLE "Configuration" (
    "id" TEXT NOT NULL PRIMARY KEY,
    "key" TEXT NOT NULL UNIQUE,
    "value" TEXT NOT NULL,
    "description" TEXT,
    "updatedAt" TIMESTAMP(3) NOT NULL
);

-- CreateIndex Policy
CREATE INDEX "Policy_policyId_idx" ON "Policy"("policyId");
CREATE INDEX "Policy_courseId_idx" ON "Policy"("courseId");
CREATE INDEX "Policy_createdAt_idx" ON "Policy"("createdAt");

-- CreateIndex AIUseLog
CREATE UNIQUE INDEX "AIUseLog_studentIdHash_courseId_assessmentId_binnedHour_key" ON "AIUseLog"("studentIdHash", "courseId", "assessmentId", "binnedHour");
CREATE INDEX "AIUseLog_courseId_assessmentId_idx" ON "AIUseLog"("courseId", "assessmentId");
CREATE INDEX "AIUseLog_binnedHour_idx" ON "AIUseLog"("binnedHour");
CREATE INDEX "AIUseLog_studentIdHash_courseId_idx" ON "AIUseLog"("studentIdHash", "courseId");

-- CreateIndex AIUseAggregate
CREATE UNIQUE INDEX "AIUseAggregate_courseId_assessmentId_key" ON "AIUseAggregate"("courseId", "assessmentId");
CREATE INDEX "AIUseAggregate_courseId_idx" ON "AIUseAggregate"("courseId");
CREATE INDEX "AIUseAggregate_updatedAt_idx" ON "AIUseAggregate"("updatedAt");

-- CreateIndex PolicyDecisionTrace
CREATE INDEX "PolicyDecisionTrace_policyId_idx" ON "PolicyDecisionTrace"("policyId");
CREATE INDEX "PolicyDecisionTrace_evaluatedAt_idx" ON "PolicyDecisionTrace"("evaluatedAt");

-- CreateIndex Configuration
CREATE INDEX "Configuration_key_idx" ON "Configuration"("key");

-- AddForeignKey
ALTER TABLE "PolicyDecisionTrace" ADD CONSTRAINT "PolicyDecisionTrace_policyId_fkey" FOREIGN KEY ("policyId") REFERENCES "Policy"("policyId") ON DELETE RESTRICT ON UPDATE CASCADE;
