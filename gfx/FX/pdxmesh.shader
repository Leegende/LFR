Includes = {
	"constants.fxh"
	"standardfuncsgfx.fxh"
	"shadow.fxh"
	"tiled_pointlights.fxh"
	"fow.fxh"
}

PixelShader =
{
	Samplers =
	{
		DiffuseMap =
		{
			Index = 0
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		SpecularMap =
		{
			Index = 1
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		NormalMap =
		{
			Index = 2
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		FlagMap =
		{
			Index = 3
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "None"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		SnowMudData =
		{
			Index = 4
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		IntelMap =
		{
			Index = 5
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		FOWNoise =
		{
			Index = 6
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		EnvironmentMap =
		{
			Index = 7
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
			Type = "Cube"
		}
		LightIndexMap =
		{
			Index = 8
			MagFilter = "Point"
			MinFilter = "Point"
			MipFilter = "Point"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		LightDataMap =
		{
			Index = 9
			MagFilter = "Point"
			MinFilter = "Point"
			MipFilter = "Point"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		GradientBorderChannel1 =
		{
			Index = 10
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}
		GradientBorderChannel2 =
		{
			Index = 11
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Clamp"
			AddressV = "Clamp"
		}	
		ProvinceSecondaryColorMap =
		{
			Index = 12
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
		FOWHeight =
		{
			Index = 13
			MagFilter = "Linear"
			MinFilter = "Linear"
			MipFilter = "Linear"
			AddressU = "Wrap"
			AddressV = "Wrap"
		}
	}
}


VertexStruct VS_INPUT_PDXMESHSTANDARD
{
    float3 vPosition		: POSITION;
	float3 vNormal      	: TEXCOORD0;
	float4 vTangent			: TEXCOORD1;
	float2 vUV0				: TEXCOORD2;
@ifdef PDX_MESH_UV1
	float2 vUV1				: TEXCOORD3;
@endif
};

VertexStruct VS_INPUT_PDXMESHSTANDARD_SKINNED
{
    float3 vPosition		: POSITION;
	float3 vNormal      	: TEXCOORD0;
	float4 vTangent			: TEXCOORD1;
	float2 vUV0				: TEXCOORD2;
@ifdef PDX_MESH_UV1
	float2 vUV1				: TEXCOORD3;
@endif
	uint4 vBoneIndex 		: TEXCOORD4;
	float3 vBoneWeight		: TEXCOORD5;
};

VertexStruct VS_OUTPUT_PDXMESHSTANDARD
{
    float4 vPosition	: PDX_POSITION;
	float3 vNormal		: TEXCOORD0;
	float3 vTangent		: TEXCOORD1;
	float3 vBitangent	: TEXCOORD2;
	float2 vUV0			: TEXCOORD3;
	float2 vUV1			: TEXCOORD4;
	float4 vPos_Height	: TEXCOORD5;
};

VertexStruct VS_OUTPUT_PDXMESHSHADOW
{
    float4 vPosition	: PDX_POSITION;
	float4 vDepthUV0	: TEXCOORD0;
};

VertexStruct VS_INPUT_DEBUGNORMAL
{
    float3 vPosition		: POSITION;
	float3 vNormal      	: TEXCOORD0;
	float4 vTangent			: TEXCOORD1;
	float2 vUV0				: TEXCOORD2;
	float2 vUV1				: TEXCOORD3;
	float  vOffset      	: TEXCOORD6;
};

VertexStruct VS_INPUT_DEBUGNORMAL_SKINNED
{
    float3 vPosition		: POSITION;
	float3 vNormal      	: TEXCOORD0;
	float4 vTangent			: TEXCOORD1;
	float2 vUV0				: TEXCOORD2;
	float2 vUV1				: TEXCOORD3;
	uint4 vBoneIndex		: TEXCOORD4;
	float3 vBoneWeight		: TEXCOORD5;
	float  vOffset      	: TEXCOORD6;
};

VertexStruct VS_OUTPUT_DEBUGNORMAL
{
    float4 vPosition : PDX_POSITION;
	float2 vUV0		 : TEXCOORD0;
	float  vOffset	 : TEXCOORD1;
};


ConstantBuffer( 1, 28 )
{
	float4x4 WorldMatrix;

	#// CMeshUserData
	float4 AtlasCoordinate;
	float vUVAnimSpeed;
};

#// this const buffer is only valid for trains
ConstantBuffer( 1, 28 )
{
	float4x4 WorldMatrix2; // an alias of WorldMatrix. i have to put a matrix here to shift train user data by 4x4 matrix since WorldMatrix is actually valud and being used
	float4 TrainColor;
	float2 TrainAlphaStart;
	float2 TrainAlphaDir;
};

ConstantBuffer( 2, 41 )
{
	float4x4 matBones[50]; // : Bones :register( c41 ); // 50 * 4 registers 41 - 241 
};


Code
[[

static const int PDXMESH_MAX_INFLUENCE = 4;

float3 SafeNormalize( float3 v, float3 fallback )
{
	float len2 = dot( v, v );
	return ( len2 > 1e-12f ) ? ( v * rsqrt( len2 ) ) : fallback;
}

]]


VertexShader =
{
	MainCode VertexPdxMeshStandard
	[[
		
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD v )
		{
		  	VS_OUTPUT_PDXMESHSTANDARD Out;
					
			float4 vPosition = float4( v.vPosition.xyz, 1.0f );
			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vNormal ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vTangent.xyz ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( cross( Out.vNormal, Out.vTangent ) * v.vTangent.w, float3( 0.0f, 0.0f, 1.0f ) );
		
			Out.vPosition = mul( WorldMatrix, vPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = v.vPosition.y;
			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );
			
			Out.vUV0 = v.vUV0;
#ifdef PDX_MESH_UV1
			Out.vUV1 = v.vUV1;
#else
			Out.vUV1 = v.vUV0;
#endif
		
			return Out;
		}
	]]

	MainCode VertexPdxMeshSearchBeam
	[[
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD v )
		{
			VS_OUTPUT_PDXMESHSTANDARD Out;

			float4 vPosition = float4( v.vPosition.xyz, 1.0f );
			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vNormal ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vTangent.xyz ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), float3( 0.0f, 0.888f, 0.460f ) ), float3( 0.0f, 1.0f, 0.0f ) );

			Out.vPosition = mul( WorldMatrix, vPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = v.vPosition.y;
			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );

			Out.vUV0 = v.vUV0;
			Out.vUV1 = float2( 1.0f, 1.0f );

			return Out;
		}
	]]

	MainCode VertexPdxMeshSearchBeamSkinned
	[[
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD_SKINNED v )
		{
			VS_OUTPUT_PDXMESHSTANDARD Out;

			float4 vPosition = float4( v.vPosition.xyz, 1.0f );
			int nIndex = clamp( int( v.vBoneIndex[0] ), 0, 49 );
			float4x4 mat = matBones[nIndex];

			float fScale = length( mul( CastTo3x3( mat ), float3( 1.0f, 0.0f, 0.0f ) ) );
			float fBeamPower = smoothstep( 0.05f, 0.98f, fScale );

			float3 vBoneOrigin = mul( mat, float4( 0.0f, 0.0f, 0.0f, 1.0f ) ).xyz;
			float3 vSkinnedPosRaw = mul( mat, vPosition ).xyz;
			float3 vSkinnedPos = ( fBeamPower > 0.002f )
				? ( vBoneOrigin + ( vSkinnedPosRaw - vBoneOrigin ) / max( fScale, 0.01f ) )
				: vBoneOrigin;

			float3 vSkinnedNormal = mul( CastTo3x3( mat ), v.vNormal );
			float3 vSkinnedTangent = mul( CastTo3x3( mat ), v.vTangent.xyz );
			float3 vSkinnedAxis = mul( CastTo3x3( mat ), float3( 0.0f, 0.888f, 0.460f ) );

			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedNormal, float3( 0.0f, 1.0f, 0.0f ) ) ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedTangent, float3( 1.0f, 0.0f, 0.0f ) ) ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedAxis, float3( 0.0f, 1.0f, 0.0f ) ) ), float3( 0.0f, 1.0f, 0.0f ) );

			Out.vPosition = mul( WorldMatrix, float4( vSkinnedPos, 1.0f ) );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = vSkinnedPos.y;
			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );

			Out.vUV0 = v.vUV0;
			Out.vUV1 = float2( fBeamPower, 1.0f );

			return Out;
		}
	]]

	MainCode VertexPdxMeshStandardSkinned
	[[
		
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD_SKINNED v )
		{
		  	VS_OUTPUT_PDXMESHSTANDARD Out;
					
			float4 vPosition = float4( v.vPosition.xyz, 1.0 );
			float4 vSkinnedPosition = float4( 0, 0, 0, 0 );
			float3 vSkinnedNormal = float3( 0, 0, 0 );
			float3 vSkinnedTangent = float3( 0, 0, 0 );
			float3 vSkinnedBitangent = float3( 0, 0, 0 );
		
			float4 vWeight = float4( v.vBoneWeight.xyz, 1.0f - v.vBoneWeight.x - v.vBoneWeight.y - v.vBoneWeight.z );
		
			for( int i = 0; i < PDXMESH_MAX_INFLUENCE; ++i )
		    {
				int nIndex = clamp( int( v.vBoneIndex[i] ), 0, 49 );
				float4x4 mat = matBones[nIndex];
				vSkinnedPosition += mul( mat, vPosition ) * vWeight[i];
		
				float3 vNormal = mul( CastTo3x3(mat), v.vNormal );
				float3 vTangent = mul( CastTo3x3(mat), v.vTangent.xyz );
				float3 vBitangent = cross( vNormal, vTangent ) * v.vTangent.w;
		
				vSkinnedNormal += vNormal * vWeight[i];
				vSkinnedTangent += vTangent * vWeight[i];
				vSkinnedBitangent += vBitangent * vWeight[i];
			}
		
			Out.vPosition = mul( WorldMatrix, vSkinnedPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = vSkinnedPosition.y;
			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );
		
			Out.vNormal = SafeNormalize( mul( CastTo3x3(WorldMatrix), SafeNormalize( vSkinnedNormal, float3( 0.0f, 1.0f, 0.0f ) ) ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3(WorldMatrix), SafeNormalize( vSkinnedTangent, float3( 1.0f, 0.0f, 0.0f ) ) ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( mul( CastTo3x3(WorldMatrix), SafeNormalize( vSkinnedBitangent, float3( 0.0f, 0.0f, 1.0f ) ) ), float3( 0.0f, 0.0f, 1.0f ) );
		
			Out.vUV0 = v.vUV0;
#ifdef PDX_MESH_UV1
			Out.vUV1 = v.vUV1;
#else
			Out.vUV1 = v.vUV0;
#endif			
			return Out;
		}
	]]

	MainCode VertexPdxMeshTornado
	[[
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD v )
		{
			VS_OUTPUT_PDXMESHSTANDARD Out;

			float localY = max( v.vPosition.y, 0.0f );
			float hNorm = saturate( localY / 3.60f );
			float swayPhase = vGlobalTime * 0.38f;
			float swayAmp = 0.075f * hNorm * hNorm;
			float3 vLocalPos = v.vPosition.xyz;
			vLocalPos.x += sin( swayPhase ) * swayAmp;
			vLocalPos.z += cos( swayPhase * 0.78f + 1.1f ) * swayAmp * 0.75f;

			float4 vPosition = float4( vLocalPos, 1.0f );
			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vNormal ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vTangent.xyz ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( cross( Out.vNormal, Out.vTangent ) * v.vTangent.w, float3( 0.0f, 0.0f, 1.0f ) );

			Out.vPosition = mul( WorldMatrix, vPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = localY;
			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );

			Out.vUV0 = v.vUV0;
			Out.vUV1 = float2( hNorm, saturate( length( v.vPosition.xz ) ) );

			return Out;
		}
	]]

	MainCode VertexPdxMeshTornadoSkinned
	[[
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD_SKINNED v )
		{
			VS_OUTPUT_PDXMESHSTANDARD Out;

			float localY = max( v.vPosition.y, 0.0f );
			float hNorm = saturate( localY / 3.60f );

			// Use primary vortex bone: keep smooth desert drift & scale fade, but extract PURE
			// vertical Y-spin so the tornado spins steadily without goofy wobbling tilt-precession!
			int nIndex = clamp( int( v.vBoneIndex[0] ), 0, 49 );
			float4x4 mat = matBones[nIndex];
			float3 vBoneOrigin = mul( mat, float4( 0.0f, 0.0f, 0.0f, 1.0f ) ).xyz;
			float3 vBoneX = mul( CastTo3x3( mat ), float3( 1.0f, 0.0f, 0.0f ) );
			float fScale = length( vBoneX );

			float2 vSpinXZ = float2( vBoneX.x, vBoneX.z );
			float spinLen = length( vSpinXZ );
			float2 vAxisX = ( spinLen > 1e-5f ) ? ( vSpinXZ / spinLen ) : float2( 1.0f, 0.0f );
			float2 vAxisZ = float2( -vAxisX.y, vAxisX.x );

			// Pure Y-axis rotation of vertex position, normal, and tangent
			float3 pRot;
			pRot.x = v.vPosition.x * vAxisX.x + v.vPosition.z * vAxisZ.x;
			pRot.y = v.vPosition.y;
			pRot.z = v.vPosition.x * vAxisX.y + v.vPosition.z * vAxisZ.y;

			// Calm, slow, dignified world-space wind lean AFTER spin (zero spinning-banana wobble!)
			float swayPhase = vGlobalTime * 0.38f + vBoneOrigin.x * 0.05f;
			float swayAmp = 0.075f * hNorm * hNorm;
			pRot.x += sin( swayPhase ) * swayAmp;
			pRot.z += cos( swayPhase * 0.78f + 1.1f ) * swayAmp * 0.75f;

			float4 vSkinnedPosition = float4( vBoneOrigin + pRot * fScale, 1.0f );

			float3 vSkinnedNormal;
			vSkinnedNormal.x = v.vNormal.x * vAxisX.x + v.vNormal.z * vAxisZ.x;
			vSkinnedNormal.y = v.vNormal.y;
			vSkinnedNormal.z = v.vNormal.x * vAxisX.y + v.vNormal.z * vAxisZ.y;

			float3 vSkinnedTangent;
			vSkinnedTangent.x = v.vTangent.x * vAxisX.x + v.vTangent.z * vAxisZ.x;
			vSkinnedTangent.y = v.vTangent.y;
			vSkinnedTangent.z = v.vTangent.x * vAxisX.y + v.vTangent.z * vAxisZ.y;

			float3 vSkinnedBitangent = cross( vSkinnedNormal, vSkinnedTangent ) * v.vTangent.w;

			Out.vPosition = mul( WorldMatrix, vSkinnedPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = vSkinnedPosition.y;
			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );

			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedNormal, float3( 0.0f, 1.0f, 0.0f ) ) ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedTangent, float3( 1.0f, 0.0f, 0.0f ) ) ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedBitangent, float3( 0.0f, 0.0f, 1.0f ) ) ), float3( 0.0f, 0.0f, 1.0f ) );

			Out.vUV0 = v.vUV0;
			Out.vUV1 = float2( hNorm, saturate( length( v.vPosition.xz ) ) );

			return Out;
		}
	]]

	MainCode VertexPdxMeshAurora
	[[
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD v )
		{
			VS_OUTPUT_PDXMESHSTANDARD Out;

			float rawRibbonId = floor( v.vUV0.x );
			float rId = ( rawRibbonId > 3.5f ) ? ( rawRibbonId - 4.0f ) : rawRibbonId;
			float h = saturate( v.vUV0.y );

			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			float4 vWorldBase = mul( WorldMatrix, float4( v.vPosition.xyz, 1.0f ) ) / wScale;

			// Continuous world-space arc phase so overlapping belt spans move in exact lockstep
			float wArc = vWorldBase.x * 0.0115f + vWorldBase.z * 0.0045f + rId * 2.399f;

			// Consistent outward normal for both front (ta.w=+1) and back (ta.w=-1) faces
			float3 vDisplaceDir = SafeNormalize( v.vNormal * v.vTangent.w, float3( 0.0f, 0.0f, 1.0f ) );

			float t = vGlobalTime;
			float heightFlex = 0.25f + 0.75f * ( h * h );
			float ribbonScale = ( rId > 2.5f ) ? 0.35f : 1.0f;

			// Visibly flowing, graceful celestial silk-curtain motion even from high zoom
			float w1 = sin( wArc * 2.1f - t * 1.05f );
			float w2 = sin( wArc * 4.6f + t * 1.55f - h * 2.2f + rId * 1.3f );
			float w3 = cos( wArc * 1.15f - t * 0.62f + rId * 0.7f );
			float dispN = ( w1 * 24.0f + w2 * 9.5f + w3 * 13.5f ) * heightFlex * ribbonScale;
			float dispY = ( sin( wArc * 1.9f - t * 0.92f ) * 10.5f + cos( wArc * 3.9f + t * 1.32f ) * 4.2f ) * heightFlex * ribbonScale;

			float3 vLocalPos = v.vPosition.xyz + vDisplaceDir * dispN + float3( 0.0f, dispY, 0.0f );
			float4 vPosition = float4( vLocalPos, 1.0f );

			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vNormal ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), v.vTangent.xyz ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( cross( Out.vNormal, Out.vTangent ) * v.vTangent.w, float3( 0.0f, 0.0f, 1.0f ) );

			Out.vPosition = mul( WorldMatrix, vPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = vLocalPos.y;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );

			Out.vUV0 = v.vUV0;
			Out.vUV1 = float2( wArc, rawRibbonId );

			return Out;
		}
	]]

	MainCode VertexPdxMeshAuroraSkinned
	[[
		VS_OUTPUT_PDXMESHSTANDARD main( const VS_INPUT_PDXMESHSTANDARD_SKINNED v )
		{
			VS_OUTPUT_PDXMESHSTANDARD Out;

			float rawRibbonId = floor( v.vUV0.x );
			float rId = ( rawRibbonId > 3.5f ) ? ( rawRibbonId - 4.0f ) : rawRibbonId;
			float h = saturate( v.vUV0.y );

			float wScale = ( abs( WorldMatrix[3][3] ) > 1e-6f ) ? WorldMatrix[3][3] : 1.0f;
			float4 vWorldBase = mul( WorldMatrix, float4( v.vPosition.xyz, 1.0f ) ) / wScale;
			float wArc = vWorldBase.x * 0.0115f + vWorldBase.z * 0.0045f + rId * 2.399f;

			float3 vDisplaceDir = SafeNormalize( v.vNormal * v.vTangent.w, float3( 0.0f, 0.0f, 1.0f ) );
			float t = vGlobalTime;
			float heightFlex = 0.25f + 0.75f * ( h * h );
			float ribbonScale = ( rId > 2.5f ) ? 0.35f : 1.0f;
			float dispN = ( sin( wArc * 2.1f - t * 1.05f ) * 24.0f + sin( wArc * 4.6f + t * 1.55f - h * 2.2f + rId * 1.3f ) * 9.5f ) * heightFlex * ribbonScale;
			float dispY = sin( wArc * 1.9f - t * 0.92f ) * 10.5f * heightFlex * ribbonScale;

			float4 vPosition = float4( v.vPosition.xyz + vDisplaceDir * dispN + float3( 0.0f, dispY, 0.0f ), 1.0f );
			float4 vSkinnedPosition = float4( 0, 0, 0, 0 );
			float3 vSkinnedNormal = float3( 0, 0, 0 );
			float3 vSkinnedTangent = float3( 0, 0, 0 );
			float3 vSkinnedBitangent = float3( 0, 0, 0 );
			float4 vWeight = float4( v.vBoneWeight.xyz, 1.0f - v.vBoneWeight.x - v.vBoneWeight.y - v.vBoneWeight.z );

			for( int i = 0; i < PDXMESH_MAX_INFLUENCE; ++i )
			{
				int nIndex = clamp( int( v.vBoneIndex[i] ), 0, 49 );
				float4x4 mat = matBones[nIndex];
				vSkinnedPosition += mul( mat, vPosition ) * vWeight[i];
				float3 vN = mul( CastTo3x3( mat ), v.vNormal );
				float3 vT = mul( CastTo3x3( mat ), v.vTangent.xyz );
				vSkinnedNormal += vN * vWeight[i];
				vSkinnedTangent += vT * vWeight[i];
				vSkinnedBitangent += cross( vN, vT ) * v.vTangent.w * vWeight[i];
			}

			Out.vPosition = mul( WorldMatrix, vSkinnedPosition );
			Out.vPos_Height.xyz = Out.vPosition.xyz;
			Out.vPos_Height.w = vSkinnedPosition.y;
			Out.vPos_Height /= wScale;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );

			Out.vNormal = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedNormal, float3( 0.0f, 1.0f, 0.0f ) ) ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vTangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedTangent, float3( 1.0f, 0.0f, 0.0f ) ) ), float3( 1.0f, 0.0f, 0.0f ) );
			Out.vBitangent = SafeNormalize( mul( CastTo3x3( WorldMatrix ), SafeNormalize( vSkinnedBitangent, float3( 0.0f, 0.0f, 1.0f ) ) ), float3( 0.0f, 0.0f, 1.0f ) );

			Out.vUV0 = v.vUV0;
			Out.vUV1 = float2( wArc, rawRibbonId );

			return Out;
		}
	]]

	MainCode VertexPdxMeshStandardShadow
	[[
		
		VS_OUTPUT_PDXMESHSHADOW main( const VS_INPUT_PDXMESHSTANDARD v )
		{
		  	VS_OUTPUT_PDXMESHSHADOW Out;
			float4 vPosition = float4( v.vPosition.xyz, 1.0 );
			Out.vPosition = mul( WorldMatrix, vPosition );
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );
			Out.vDepthUV0 = float4( Out.vPosition.zw, v.vUV0 );
			return Out;
		}
	]]

	MainCode VertexPdxMeshStandardSkinnedShadow
	[[
	
		VS_OUTPUT_PDXMESHSHADOW main( const VS_INPUT_PDXMESHSTANDARD_SKINNED v )
		{
		  	VS_OUTPUT_PDXMESHSHADOW Out;
					
			float4 vPosition = float4( v.vPosition.xyz, 1.0 );
			float4 vSkinnedPosition = float4( 0, 0, 0, 0 );
		
			float4 vWeight = float4( v.vBoneWeight.xyz, 1.0f - v.vBoneWeight.x - v.vBoneWeight.y - v.vBoneWeight.z );
		
			for( int i = 0; i < PDXMESH_MAX_INFLUENCE; ++i )
		    {
				int nIndex = clamp( int( v.vBoneIndex[i] ), 0, 49 );
				float4x4 mat = matBones[nIndex];
				vSkinnedPosition += mul( mat, vPosition ) * vWeight[i];
			}
		
			Out.vPosition = mul( WorldMatrix, vSkinnedPosition );
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );
			Out.vDepthUV0 = float4( Out.vPosition.zw, v.vUV0 );
			return Out;
		}
	]]

	MainCode VertexDebugNormal
	[[
		
		VS_OUTPUT_DEBUGNORMAL main( const VS_INPUT_DEBUGNORMAL v )
		{
		  	VS_OUTPUT_DEBUGNORMAL Out;
		
			Out.vPosition = mul( WorldMatrix, float4( v.vPosition.xyz, 1.0 ) );
			Out.vPosition.xyz += mul( CastTo3x3(WorldMatrix), v.vNormal ) * v.vOffset * 0.3f;
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );	
		
			Out.vUV0 = v.vUV0;
			Out.vOffset = v.vOffset; 
		
			return Out;
		}
	]]

	MainCode VertexDebugNormalSkinned
	[[
		
		VS_OUTPUT_DEBUGNORMAL main( const VS_INPUT_DEBUGNORMAL_SKINNED v )
		{
		  	VS_OUTPUT_DEBUGNORMAL Out;
					
			float4 vPosition = float4( v.vPosition.xyz, 1.0 );
			float4 vSkinnedPosition = float4( 0, 0, 0, 0 );
			float3 vSkinnedNormal = float3( 0, 0, 0 );
		
			float4 vWeight = float4( v.vBoneWeight.xyz, 1.0f - v.vBoneWeight.x - v.vBoneWeight.y - v.vBoneWeight.z );
		
			for( int i = 0; i < PDXMESH_MAX_INFLUENCE; ++i )
		    {
				int nIndex = clamp( int( v.vBoneIndex[i] ), 0, 49 );
				float4x4 mat = matBones[nIndex];
				vSkinnedPosition += mul( mat, vPosition ) * vWeight[i];	
				vSkinnedNormal += mul( CastTo3x3(mat), v.vNormal ) * vWeight[i];
			}
		
			Out.vPosition = mul( WorldMatrix, vSkinnedPosition );
			vSkinnedNormal = SafeNormalize( mul( CastTo3x3(WorldMatrix), vSkinnedNormal ), float3( 0.0f, 1.0f, 0.0f ) );
			Out.vPosition.xyz += vSkinnedNormal * v.vOffset * 0.3f * WorldMatrix[ 3 ][ 3 ];
			Out.vPosition = mul( ViewProjectionMatrix, Out.vPosition );	
		
			Out.vUV0 = v.vUV0;
			Out.vOffset = v.vOffset; 
			return Out;
		}
	]]
}

PixelShader =
{

	MainCode PixelPdxMeshStandard
	[[
		float3 ApplySnowMesh( float3 vColor, float3 vPos, float3 vInNormal, inout float3 vNormal, float4 vFoWColor, out float vSnowAlpha, out float vSnowCover )
		{
			float vIsSnow = GetSnow( vFoWColor );
			if ( vIsSnow <= 0.0f )
			{
				vSnowAlpha = 0.0f;
				vSnowCover = 0.0f;
				return vColor;
			}

			float vSnowAmount = smoothstep( 0.0f, 1.0f, vIsSnow );
			float vUp = saturate( max( vNormal.y, vInNormal.y * 0.90f ) );

#ifdef MIO_LIGHT_SNOW
			// Subtle snow dusting on farm/rural roofs only; keep walls clean and colorful
			float vRoofMask = smoothstep( 0.52f, 0.90f, vUp );
			float vLedgeFrost = smoothstep( 0.30f, 0.64f, vUp ) * 0.04f;
			float vWallFrost = 0.0f;
			float vRoofStrength = 0.24f;
#else
			// Harmonized LFR winter frost on upward-facing roofs/flat tops; keep facades & roof detail readable
			float vRoofMask = smoothstep( 0.48f, 0.88f, vUp );
			float vLedgeFrost = smoothstep( 0.26f, 0.60f, vUp ) * 0.06f;
			float vWallFrost = 0.0f;
			float vRoofStrength = 0.36f;
#endif

			float vDrift = 0.90f + 0.20f * SnowNoise2D( vPos.xz * 0.45f + float2( 5.1f, 13.7f ) );
			float vCamSnowFade = lerp( 0.72f, 1.0f, cam_distance( 50.0f, 260.0f ) );

			float vCover = saturate( vSnowAmount * max( vRoofMask * vRoofStrength * vDrift, max( vLedgeFrost, vWallFrost ) ) ) * vCamSnowFade;

			float3 vMeshSnowColor = SNOW_COLOR * 0.70f;
			vColor = lerp( vColor, vMeshSnowColor, vCover );
			vNormal = SafeNormalize( lerp( vNormal, float3( 0.0f, 1.0f, 0.0f ), vCover * vRoofMask * 0.14f ), vNormal );

			vSnowCover = vCover;
			vSnowAlpha = vCover;

			return vColor;
		}

		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float2 vUV0 = In.vUV0;

		#ifdef UV_ANIM
			const float SPEED_SCALE = 2.0f;
			float t = frac(vGlobalTime * vUVAnimSpeed * SPEED_SCALE);
			vUV0.y += t;
		#endif
		
		#ifdef ATLAS
			float4 vDiffuse = tex2D( DiffuseMap, (vUV0 + AtlasCoordinate.xy) / max( AtlasCoordinate.zw, vec2( 1e-5f ) ) );
		#elif defined(CITY_ANTI_FLICKER)
			float4 vDiffuse = tex2Dbias( DiffuseMap, float4( vUV0, 0.0f, 0.45f ) );
		#else
			float4 vDiffuse = tex2D( DiffuseMap, vUV0 );
		#endif	

		#ifdef ALPHA_TEST
			clip(vDiffuse.a - 1.0);
		#endif
		
			float3 vPos = In.vPos_Height.xyz;
		
			float3 vColor = vDiffuse.rgb;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );
		#ifdef CITY_ANTI_FLICKER
			float4 vProperties = tex2Dbias( SpecularMap, float4( vUV0, 0.0f, 0.75f ) );
		#else
			float4 vProperties = tex2D( SpecularMap, vUV0 );
		#endif
			
			LightingProperties lightingProperties;
			
		#ifdef PDX_IMPROVED_BLINN_PHONG
		#ifdef CITY_ANTI_FLICKER
			float4 vNormalMap = tex2Dbias( NormalMap, float4( vUV0, 0.0f, 0.75f ) );
		#else
			float4 vNormalMap = tex2D( NormalMap, vUV0 );
		#endif
			
			#ifdef EMISSIVE
				float vEmissive = vNormalMap.b;
			#endif
			float3 vNormalSample =  UnpackRRxGNormal(vNormalMap);
			
			lightingProperties._Glossiness = vProperties.a;
		#ifdef CITY_ANTI_FLICKER
			lightingProperties._Glossiness = min( lightingProperties._Glossiness, 0.22f );
		#endif
			lightingProperties._NonLinearGlossiness = GetNonLinearGlossiness(lightingProperties._Glossiness);
		#else
			#ifdef EMISSIVE
				float vEmissive = vProperties.b;
			#endif
			float3 vNormalSample = UnpackNormal( NormalMap, vUV0 );
			
			lightingProperties._SpecularColor = vec3(vProperties.a);
			#ifdef GLOSSINESS
				lightingProperties._Glossiness = vProperties.g * 2048.0 * vProperties.g + 0.00001; // Small epsilon to avoid 0^0
			#else
				lightingProperties._Glossiness = SPECULAR_WIDTH;
			#endif
			lightingProperties._NonLinearGlossiness = 1.0f;
		#endif
		
			float3x3 TBN = Create3x3( SafeNormalize( In.vTangent, float3( 1.0f, 0.0f, 0.0f ) ), SafeNormalize( In.vBitangent, float3( 0.0f, 0.0f, 1.0f ) ), vInNormal );
			float3 vNormal = SafeNormalize( mul( vNormalSample, TBN ), vInNormal );
			
			// self shadowing
			float fShadowTerm = 1.0f;//CalculateShadowCascaded(vPos, ShadowMap);
			//fShadowTerm = (1.0f - SHADOW_WEIGHT_MESH) + SHADOW_WEIGHT_MESH * fShadowTerm;

			float vSnowAlpha = 0.0f;
			float vSnowCover = 0.0f;
		#ifdef PDX_SNOW
			float4 vFoWColor = GetMudSnowColor( vPos, SnowMudData );
			vColor = ApplySnowMesh( vColor, vPos, vInNormal, vNormal, vFoWColor, vSnowAlpha, vSnowCover );	
		#endif

		#ifdef PDX_GRADIENT_BORDERS
			// Gradient Borders
			float2 map_uv = float2( ( ( vPos.x+0.5f ) / MAP_SIZE_X ), ( ( vPos.z+0.5f-MAP_SIZE_Y ) / -MAP_SIZE_Y ));
			
			float vBloomAlpha = 0.0f;
			gradient_border_apply( vColor.rgb, vNormal, map_uv, GradientBorderChannel1, GradientBorderChannel2, 1.0f, vGBCamDistOverride_GBOutlineCutoff.zw, vGBCamDistOverride_GBOutlineCutoff.xy, vBloomAlpha );

			// Secondary color mask
			secondary_color_mask( vColor.rgb, vNormal, map_uv, ProvinceSecondaryColorMap, vBloomAlpha );	
		#endif
		
			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );
			lightingProperties._WorldSpacePos = vPos;
			lightingProperties._ToCameraDir = vToCamDir;
			lightingProperties._Normal = vNormal;

		#ifdef PDX_IMPROVED_BLINN_PHONG
			float SpecRemapped = vProperties.g * vProperties.g * 0.4;
		#ifdef CITY_ANTI_FLICKER
			SpecRemapped *= 0.35f;
		#endif
			float MetalnessRemapped = 1.0 - (1.0 - vProperties.b) * (1.0 - vProperties.b);
		#ifdef PDX_SNOW
			MetalnessRemapped *= ( 1.0f - vSnowCover * 0.65f );
			SpecRemapped = lerp( SpecRemapped, min( SpecRemapped, 0.025f ), vSnowCover );
			lightingProperties._Glossiness = lerp( lightingProperties._Glossiness, min( lightingProperties._Glossiness, 0.12f ), vSnowCover );
			lightingProperties._NonLinearGlossiness = GetNonLinearGlossiness( lightingProperties._Glossiness );
		#endif
			lightingProperties._Diffuse = MetalnessToDiffuse(MetalnessRemapped, vColor);
			lightingProperties._SpecularColor = MetalnessToSpec(MetalnessRemapped, vColor, SpecRemapped);
		#else
			lightingProperties._Diffuse = vColor;
		#endif
			
			float3 diffuseLight = vec3(0.0);
			float3 specularLight = vec3(0.0);
			float3 vGlobalNormal = CalcGlobeNormal( vPos.xz );
			float vDayNightFactor = DayNightFactor( vGlobalNormal );

			CalculateSunLightCached(lightingProperties, fShadowTerm, vGlobalNormal, vDayNightFactor, diffuseLight, specularLight);
		
		#ifdef PDX_IMPROVED_BLINN_PHONG
			float3 vEyeDir = -vToCamDir;
			float3 reflection = reflect( vEyeDir, vNormal );
			float MipmapIndex = GetEnvmapMipLevel(lightingProperties._Glossiness); 
			
			float3 reflectiveColor = texCUBElod( EnvironmentMap, float4(reflection, MipmapIndex) ).rgb * CubemapIntensity;
		#ifdef CITY_ANTI_FLICKER
			reflectiveColor *= 0.25f;
		#endif
			specularLight += reflectiveColor * FresnelGlossy(lightingProperties._SpecularColor, -vEyeDir, lightingProperties._Normal, lightingProperties._Glossiness);
		#endif
		
		#ifdef PDX_SNOW
			vColor = ComposeLightSnowCached(lightingProperties, diffuseLight, specularLight, vSnowAlpha, vDayNightFactor);
		#else
			vColor = ComposeLightMeshCached(lightingProperties, diffuseLight, specularLight, vSnowAlpha, vDayNightFactor);
		#endif

			float alpha = 0.0f;
		#ifdef EMISSIVE
			vEmissive = vEmissive * vDayNightFactor;
			vColor = lerp( vColor, vDiffuse.rgb, vEmissive );
			alpha = vEmissive;
		#endif
		
			float FogColorFactor = 0.0;
			float FogAlphaFactor = 0.0;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0 /*In.vPos_Height.w * 1.0 + 2.5*/, FOWNoise, FOWHeight, IntelMap);
			vColor = ApplyFOW( vColor, FogColorFactor, min( FogAlphaFactor, NegFogMultiplier ) );

			vColor.rgb = DayNightCached( vColor.rgb, vDayNightFactor );

			DebugReturn(vColor, lightingProperties, fShadowTerm);
			
		#ifdef TRAIN
			alpha = TrainColor.a;
			vColor *= TrainColor.rgb;
			float2 toPos = vPos.xz - TrainAlphaStart;
			float cosPos2d = dot( toPos, TrainAlphaDir );
			float clipalpha = step( 0.0f, cosPos2d );
			float smoothalpha = smoothstep( 0.0f, 2.5f, length( toPos ) );

			alpha *= clipalpha * smoothalpha;

			return float4(vColor, alpha);
		#else
			return float4(vColor, max(alpha, MinMeshAlpha));
		#endif
		}
	]]


	MainCode PixelPdxMeshTornadoCore
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float2 uvBase = In.vUV0;
			float hNorm = saturate( In.vUV1.x );

			// Smooth, calm, cohesive rising spiral flow (exact integer U scales -> zero seam/strobe!)
			float2 uv1 = float2( uvBase.x + vGlobalTime * 0.16f, uvBase.y - vGlobalTime * 0.26f );
			float2 uv2 = float2( uvBase.x * 2.0f + vGlobalTime * 0.24f + 0.37f, uvBase.y * 2.0f - vGlobalTime * 0.38f + 0.19f );

			float4 vDiff1 = tex2D( DiffuseMap, uv1 );
			float4 vDiff2 = tex2D( DiffuseMap, uv2 );
			float3 vAlbedo = lerp( vDiff1.rgb, vDiff2.rgb, 0.28f );
			float swirlDensity = saturate( vDiff1.a * 0.66f + vDiff2.a * 0.44f );

			// Match main funnel warm Sahara sand grading seamlessly (no hard dark inner rim)
			vAlbedo *= lerp( 0.88f, 1.06f, hNorm );

			float3 vPos = In.vPos_Height.xyz;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );

			float4 vProps1 = tex2D( SpecularMap, uv1 );
			float4 vProps2 = tex2D( SpecularMap, uv2 );
			float4 vProperties = lerp( vProps1, vProps2, 0.30f );

			float4 vNorm1 = tex2D( NormalMap, uv1 );
			float4 vNorm2 = tex2D( NormalMap, uv2 );
			float3 vNormalSample = SafeNormalize( lerp( UnpackRRxGNormal( vNorm1 ), UnpackRRxGNormal( vNorm2 ), 0.30f ), float3( 0.0f, 0.0f, 1.0f ) );
			float vCrestHighlight = saturate( lerp( vNorm1.b, vNorm2.b, 0.35f ) );

			float3x3 TBN = Create3x3( SafeNormalize( In.vTangent, float3( 1.0f, 0.0f, 0.0f ) ), SafeNormalize( In.vBitangent, float3( 0.0f, 0.0f, 1.0f ) ), vInNormal );
			float3 vNormal = SafeNormalize( mul( vNormalSample, TBN ), vInNormal );

			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );

			LightingProperties lightingProperties;
			lightingProperties._WorldSpacePos = vPos;
			lightingProperties._ToCameraDir = vToCamDir;
			lightingProperties._Normal = vNormal;
			lightingProperties._Glossiness = vProperties.a;
			lightingProperties._NonLinearGlossiness = GetNonLinearGlossiness( lightingProperties._Glossiness );

			float SpecRemapped = vProperties.g * vProperties.g * 0.22f;
			float MetalnessRemapped = 0.0f;
			lightingProperties._Diffuse = MetalnessToDiffuse( MetalnessRemapped, vAlbedo );
			lightingProperties._SpecularColor = MetalnessToSpec( MetalnessRemapped, vAlbedo, SpecRemapped );

			float3 diffuseLight = vec3( 0.0 );
			float3 specularLight = vec3( 0.0 );
			float3 vGlobalNormal = CalcGlobeNormal( vPos.xz );
			float vDayNightFactor = DayNightFactor( vGlobalNormal );

			CalculateSunLightCached( lightingProperties, 1.0f, vGlobalNormal, vDayNightFactor, diffuseLight, specularLight );
			float3 vColor = ComposeLightMeshCached( lightingProperties, diffuseLight, specularLight, 0.0f, vDayNightFactor );

			float3 warmBounce = vAlbedo * float3( 0.56f, 0.45f, 0.32f ) * vDayNightFactor;
			vColor = max( vColor, warmBounce );

			float sunLit = saturate( dot( diffuseLight, float3( 0.30f, 0.59f, 0.11f ) ) );
			vColor += float3( 0.95f, 0.81f, 0.57f ) * ( 0.12f * vCrestHighlight * sunLit ) * vDayNightFactor;

			float NdotV = saturate( abs( dot( vInNormal, vToCamDir ) ) );
			// Dissolve completely BEFORE the core rim lip at v = 0.584 so no hard circular overlap appears
			float fadeBot = smoothstep( 0.0f, 0.06f, uvBase.y );
			float fadeTop = smoothstep( 0.54f, 0.24f, uvBase.y + ( 0.5f - swirlDensity ) * 0.08f );
			float silSoft = smoothstep( 0.06f, 0.36f, NdotV );
			float densityCore = lerp( 0.72f, 1.0f, swirlDensity );
			float finalAlpha = saturate( densityCore * fadeBot * fadeTop * silSoft * 0.90f );

			float FogColorFactor = 0.0f;
			float FogAlphaFactor = 0.0f;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0f, FOWNoise, FOWHeight, IntelMap );
			vColor = ApplyFOW( vColor, FogColorFactor, min( FogAlphaFactor, NegFogMultiplier ) );
			vColor.rgb = DayNightCached( vColor.rgb, vDayNightFactor );

			return float4( vColor, finalAlpha );
		}
	]]


	MainCode PixelPdxMeshTornado
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float2 uvBase = In.vUV0;
			float layerId = floor( uvBase.y );
			float layerT = saturate( ( frac( uvBase.y ) - 0.002f ) / 0.996f );
			float hNorm = saturate( In.vUV1.x );

			// Smooth, calm, cohesive rising spiral flow matching PdxMeshTornadoCore identically!
			// Exact integer horizontal UV scales (1.0 and 2.0) guarantee ZERO vertical wrap seam!
			float2 uv1 = float2( uvBase.x + vGlobalTime * 0.16f, uvBase.y - vGlobalTime * 0.26f );
			float2 uv2 = float2( uvBase.x * 2.0f + vGlobalTime * 0.24f + 0.37f, uvBase.y * 2.0f - vGlobalTime * 0.38f + 0.19f );

			float4 vDiff1 = tex2D( DiffuseMap, uv1 );
			float4 vDiff2 = tex2D( DiffuseMap, uv2 );
			float3 vAlbedo = lerp( vDiff1.rgb, vDiff2.rgb, 0.28f );
			float swirlDensity = saturate( vDiff1.a * 0.66f + vDiff2.a * 0.44f );

			// Clean warm Sahara sand grading per layer (NO muddy dark grey, NO glitchy ribbons!)
			if ( layerId < 0.5f )
			{
				// Layer 0: Wide swirling upper funnel interior bowl
				vAlbedo *= lerp( 0.72f, 0.98f, layerT );
			}
			else if ( layerId < 1.5f )
			{
				// Layer 1: Sculpted high-res main 3D funnel cone & wide trumpet crown
				vAlbedo *= lerp( 0.93f, 1.12f, hNorm );
			}
			else if ( layerId < 2.5f )
			{
				// Layer 2: Compact velvety ground touchdown sand swirl
				vAlbedo *= lerp( 0.96f, 0.91f, layerT );
			}
			else if ( layerId < 3.5f )
			{
				// Layer 3: Soft sunlit outer billowing dust veil
				vAlbedo *= lerp( 1.00f, 1.14f, hNorm );
			}
			else
			{
				// Layer 4: Wide billowing swirling top-crown cloud deck (warm deep eye -> sunlit crown)
				vAlbedo *= lerp( 0.78f, 1.14f, layerT );
			}

			float3 vPos = In.vPos_Height.xyz;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );

			float4 vProps1 = tex2D( SpecularMap, uv1 );
			float4 vProps2 = tex2D( SpecularMap, uv2 );
			float4 vProperties = lerp( vProps1, vProps2, 0.30f );

			float4 vNorm1 = tex2D( NormalMap, uv1 );
			float4 vNorm2 = tex2D( NormalMap, uv2 );
			float3 vNormalSample = SafeNormalize( lerp( UnpackRRxGNormal( vNorm1 ), UnpackRRxGNormal( vNorm2 ), 0.30f ), float3( 0.0f, 0.0f, 1.0f ) );
			float vCrestHighlight = saturate( lerp( vNorm1.b, vNorm2.b, 0.35f ) );

			float3x3 TBN = Create3x3( SafeNormalize( In.vTangent, float3( 1.0f, 0.0f, 0.0f ) ), SafeNormalize( In.vBitangent, float3( 0.0f, 0.0f, 1.0f ) ), vInNormal );
			float3 vNormal = SafeNormalize( mul( vNormalSample, TBN ), vInNormal );

			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );

			LightingProperties lightingProperties;
			lightingProperties._WorldSpacePos = vPos;
			lightingProperties._ToCameraDir = vToCamDir;
			lightingProperties._Normal = vNormal;
			lightingProperties._Glossiness = vProperties.a;
			lightingProperties._NonLinearGlossiness = GetNonLinearGlossiness( lightingProperties._Glossiness );

			float SpecRemapped = vProperties.g * vProperties.g * 0.22f;
			float MetalnessRemapped = 0.0f;
			lightingProperties._Diffuse = MetalnessToDiffuse( MetalnessRemapped, vAlbedo );
			lightingProperties._SpecularColor = MetalnessToSpec( MetalnessRemapped, vAlbedo, SpecRemapped );

			float3 diffuseLight = vec3( 0.0 );
			float3 specularLight = vec3( 0.0 );
			float3 vGlobalNormal = CalcGlobeNormal( vPos.xz );
			float vDayNightFactor = DayNightFactor( vGlobalNormal );

			CalculateSunLightCached( lightingProperties, 1.0f, vGlobalNormal, vDayNightFactor, diffuseLight, specularLight );
			float3 vColor = ComposeLightMeshCached( lightingProperties, diffuseLight, specularLight, 0.0f, vDayNightFactor );

			// Warm desert-sand bounce keeps shaded side clean golden-ochre
			float3 warmBounce = vAlbedo * float3( 0.56f, 0.45f, 0.32f ) * vDayNightFactor;
			vColor = max( vColor, warmBounce );

			// Sunlit golden-sand wind crest scatter ONLY on sunlit side (NO white neon glass rim!)
			float sunLit = saturate( dot( diffuseLight, float3( 0.30f, 0.59f, 0.11f ) ) );
			vColor += float3( 0.96f, 0.82f, 0.58f ) * ( 0.15f * vCrestHighlight * sunLit + 0.06f * hNorm * sunLit ) * vDayNightFactor;

			// Solid-feeling core + silky soft outer silhouette & wide crown dissolve
			float NdotV = saturate( abs( dot( vInNormal, vToCamDir ) ) );
			float fadeBot = 1.0f;
			float fadeTop = 1.0f;
			float silSoft = 1.0f;
			float densityCore = swirlDensity;
			float layerOpacity = 0.90f;

			if ( layerId < 0.5f )
			{
				// Layer 0: Wide swirling upper funnel interior bowl (soft feathered lower entry & silhouette)
				fadeBot = smoothstep( 0.0f, 0.30f, layerT + ( swirlDensity - 0.5f ) * 0.14f );
				fadeTop = smoothstep( 1.0f, 0.74f, layerT + ( 0.5f - swirlDensity ) * 0.16f );
				silSoft = smoothstep( 0.08f, 0.38f, NdotV );
				densityCore = lerp( 0.76f, 1.0f, swirlDensity );
				layerOpacity = 0.92f;
			}
			else if ( layerId < 1.5f )
			{
				// Layer 1: Sculpted main 3D funnel cone (stays dense & wide all the way to 86% crown!)
				fadeBot = smoothstep( 0.0f, 0.08f, layerT );
				fadeTop = smoothstep( 1.0f, 0.78f, layerT + ( 0.5f - swirlDensity ) * 0.14f );
				silSoft = smoothstep( 0.04f, 0.26f, NdotV );
				densityCore = lerp( 0.84f, 1.0f, swirlDensity );
				layerOpacity = 0.96f;
			}
			else if ( layerId < 2.5f )
			{
				// Layer 2: Compact velvety ground touchdown swirl collar (seamless merge into stem & ground)
				fadeBot = smoothstep( 0.0f, 0.42f, layerT + ( swirlDensity - 0.5f ) * 0.18f );
				fadeTop = smoothstep( 1.0f, 0.44f, layerT + ( 0.5f - swirlDensity ) * 0.16f );
				silSoft = smoothstep( 0.08f, 0.36f, NdotV );
				densityCore = lerp( 0.48f, 1.0f, swirlDensity );
				layerOpacity = 0.76f;
			}
			else if ( layerId < 3.5f )
			{
				// Layer 3: Soft sunlit outer billowing dust veil & crown haze
				fadeBot = smoothstep( 0.0f, 0.24f, layerT + ( swirlDensity - 0.5f ) * 0.16f );
				fadeTop = smoothstep( 1.0f, 0.70f, layerT + ( 0.5f - swirlDensity ) * 0.20f );
				silSoft = smoothstep( 0.08f, 0.44f, NdotV );
				densityCore = lerp( 0.44f, 1.0f, swirlDensity );
				layerOpacity = 0.52f;
			}
			else
			{
				// Layer 4: Silky swirling top-crown mist bridging inner vortex mouth (soft inner & outer dissolve!)
				fadeBot = smoothstep( 0.0f, 0.28f, layerT + ( swirlDensity - 0.5f ) * 0.14f );
				fadeTop = smoothstep( 1.0f, 0.42f, layerT + ( 0.5f - swirlDensity ) * 0.24f );
				silSoft = smoothstep( 0.08f, 0.34f, NdotV );
				densityCore = lerp( 0.70f, 1.0f, swirlDensity );
				layerOpacity = 0.82f;
			}

			float finalAlpha = saturate( densityCore * fadeBot * fadeTop * silSoft * layerOpacity * 1.15f );

			float FogColorFactor = 0.0f;
			float FogAlphaFactor = 0.0f;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0f, FOWNoise, FOWHeight, IntelMap );
			vColor = ApplyFOW( vColor, FogColorFactor, min( FogAlphaFactor, NegFogMultiplier ) );
			vColor.rgb = DayNightCached( vColor.rgb, vDayNightFactor );

			return float4( vColor, finalAlpha );
		}
	]]


	MainCode PixelPdxMeshTumbleweed
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float4 vDiffuse = tex2D( DiffuseMap, In.vUV0 );
			clip( vDiffuse.a - 0.42f );

			float3 vPos = In.vPos_Height.xyz;
			float3 vColor = vDiffuse.rgb;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );
			float4 vProperties = tex2D( SpecularMap, In.vUV0 );
			float4 vNormalMap = tex2D( NormalMap, In.vUV0 );
			float3 vNormalSample = UnpackRRxGNormal( vNormalMap );

			float3x3 TBN = Create3x3( SafeNormalize( In.vTangent, float3( 1.0f, 0.0f, 0.0f ) ), SafeNormalize( In.vBitangent, float3( 0.0f, 0.0f, 1.0f ) ), vInNormal );
			float3 vNormal = SafeNormalize( mul( vNormalSample, TBN ), vInNormal );
			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );

			LightingProperties lightingProperties;
			lightingProperties._WorldSpacePos = vPos;
			lightingProperties._ToCameraDir = vToCamDir;
			lightingProperties._Normal = vNormal;
			lightingProperties._Glossiness = vProperties.a;
			lightingProperties._NonLinearGlossiness = GetNonLinearGlossiness( lightingProperties._Glossiness );

			float SpecRemapped = vProperties.g * vProperties.g * 0.4f;
			float MetalnessRemapped = 1.0f - ( 1.0f - vProperties.b ) * ( 1.0f - vProperties.b );
			lightingProperties._Diffuse = MetalnessToDiffuse( MetalnessRemapped, vColor );
			lightingProperties._SpecularColor = MetalnessToSpec( MetalnessRemapped, vColor, SpecRemapped );

			float3 diffuseLight = vec3( 0.0 );
			float3 specularLight = vec3( 0.0 );
			float3 vGlobalNormal = CalcGlobeNormal( vPos.xz );
			float vDayNightFactor = DayNightFactor( vGlobalNormal );

			CalculateSunLightCached( lightingProperties, 1.0f, vGlobalNormal, vDayNightFactor, diffuseLight, specularLight );
			vColor = ComposeLightMeshCached( lightingProperties, diffuseLight, specularLight, 0.0f, vDayNightFactor );

			float NdotV = saturate( abs( dot( vInNormal, vToCamDir ) ) );
			float fresnelRim = pow( saturate( 1.0f - NdotV ), 2.4f );
			vColor += float3( 1.0f, 0.93f, 0.74f ) * ( 0.26f * fresnelRim + 0.16f * vNormalMap.b ) * vDayNightFactor;

			float FogColorFactor = 0.0f;
			float FogAlphaFactor = 0.0f;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0f, FOWNoise, FOWHeight, IntelMap );
			vColor = ApplyFOW( vColor, FogColorFactor, min( FogAlphaFactor, NegFogMultiplier ) );
			vColor.rgb = DayNightCached( vColor.rgb, vDayNightFactor );

			return float4( vColor, 1.0f );
		}
	]]
	
	
	MainCode PixelPdxMeshBuilding
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float2 vUV0 = In.vUV0;

		#ifdef ATLAS
			float4 vDiffuse = tex2D( DiffuseMap, (vUV0 + AtlasCoordinate.xy) / max( AtlasCoordinate.zw, vec2( 1e-5f ) ) );
		#else
			float4 vDiffuse = tex2D( DiffuseMap, vUV0 );
		#endif	

		#ifdef ALPHA_TEST
			clip(vDiffuse.a - 1.0);
		#endif
		
			float3 vPos = In.vPos_Height.xyz;
			float3 vColor = vDiffuse.rgb;

			// Fog of War
			float FogColorFactor = 0.0;
			float FogAlphaFactor = 0.0;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0, FOWNoise, FOWHeight, IntelMap);
			vColor = ApplyFOW( vColor, FogColorFactor, min( FogAlphaFactor, NegFogMultiplier ) );

			// Distance Fog
			vColor.rgb = ApplyDistanceFog( vColor.rgb, vPos );			

			return float4(vColor, 1.0f);
		}
	]]

	MainCode PixelPdxMeshBorder
	[[
	
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float4 vDiffuse = tex2D( DiffuseMap, In.vUV0 );
			
		#ifdef ALPHA_TEST
			clip(vDiffuse.a - 1.0);
		#endif
			
			float3 vPos = In.vPos_Height.xyz;
		
			float3 vColor = vDiffuse.rgb;
			float4 vProperties = tex2D( SpecularMap, In.vUV0 );
			
			float4 vNormalMap = tex2D( NormalMap, In.vUV0 );
			float3 vNormalSample = UnpackRRxGNormal(vNormalMap);
			
			LightingProperties lightingProperties;
			lightingProperties._Glossiness = vProperties.a;
			lightingProperties._NonLinearGlossiness = GetNonLinearGlossiness(lightingProperties._Glossiness);
		
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );
			float3x3 TBN = Create3x3( SafeNormalize( In.vTangent, float3( 1.0f, 0.0f, 0.0f ) ), SafeNormalize( In.vBitangent, float3( 0.0f, 0.0f, 1.0f ) ), vInNormal );
			float3 vNormal = SafeNormalize( mul( vNormalSample, TBN ), vInNormal );

			lightingProperties._WorldSpacePos = vPos;
			lightingProperties._ToCameraDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );
			lightingProperties._Normal = vNormal;

			float SpecRemapped = vProperties.g * vProperties.g * 0.4;
			float MetalnessRemapped = 1.0 - (1.0 - vProperties.b) * (1.0 - vProperties.b);
			lightingProperties._Diffuse = MetalnessToDiffuse(MetalnessRemapped, vColor);
			lightingProperties._SpecularColor = MetalnessToSpec(MetalnessRemapped, vColor, SpecRemapped);
			
			float3 diffuseLight = vec3(0.0);
			float3 specularLight = vec3(0.0);
			ImprovedBlinnPhong(BORDER_SUN_INTENSITY, SafeNormalize( BORDER_SUN_DIRECTION, float3( 0.0f, 1.0f, 0.0f ) ), lightingProperties, diffuseLight, specularLight);
		
			//float3 vEyeDir = normalize( vPos - vCamPos.xyz );
			//float3 reflection = reflect( vEyeDir, vNormal );
			//float MipmapIndex = GetEnvmapMipLevel(lightingProperties._Glossiness); 
			
			//float3 reflectiveColor = texCUBElod( EnvironmentMap, float4(reflection, MipmapIndex) ).rgb * CubemapIntensity;
			//specularLight += reflectiveColor * FresnelGlossy(lightingProperties._SpecularColor, -vEyeDir, lightingProperties._Normal, lightingProperties._Glossiness);
		
			float3 DayAmbientColors[6];
			DayAmbientColors[0] = AmbientPosX;
			DayAmbientColors[1] = AmbientNegX;
			DayAmbientColors[2] = AmbientPosY;
			DayAmbientColors[3] = AmbientNegY;
			DayAmbientColors[4] = AmbientPosZ;
			DayAmbientColors[5] = AmbientNegZ;
		
			float3 vAmbientColor = AmbientLight(lightingProperties._Normal, 0.0, DayAmbientColors, DayAmbientColors);
			float3 diffuse = ((vAmbientColor + diffuseLight) * lightingProperties._Diffuse) * HdrRange;
			vColor = diffuse + specularLight;

			//vColor.rgb = ApplyDistanceFog( vColor.rgb, vPos );			
			
			return float4( vColor, 0 );
		}
	]]

	MainCode PixelPdxMeshSearchBeam
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float fBeamPower = saturate( In.vUV1.x );
			clip( fBeamPower - 0.002f );

			float2 uv = In.vUV0;
			float t = saturate( uv.y );

			float3 vPos = In.vPos_Height.xyz;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );
			float3 vBeamAxis = SafeNormalize( In.vBitangent, float3( 0.0f, 1.0f, 0.0f ) );
			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );

			// Camera-angle-invariant radial beam profile: 0.0 at silhouette rim -> 1.0 along beam core
			float3 vRadialNormal = SafeNormalize( vInNormal - vBeamAxis * dot( vInNormal, vBeamAxis ), vInNormal );
			float3 vCamPerpRaw = vToCamDir - vBeamAxis * dot( vToCamDir, vBeamAxis );
			float perpLen = length( vCamPerpRaw );
			float3 vCamPerp = ( perpLen > 1e-4f ) ? ( vCamPerpRaw / perpLen ) : vRadialNormal;
			float NdotV = lerp( 0.82f, saturate( abs( dot( vRadialNormal, vCamPerp ) ) ), smoothstep( 0.06f, 0.26f, perpLen ) );

			float outerSheath = pow( NdotV, 1.90f );
			float midBeam     = pow( NdotV, 3.80f );
			float innerCore   = pow( NdotV, 7.80f );

			// Smooth aperture entry at searchlight mirror + inverse-square atmospheric sky fade
			float lensEntry   = smoothstep( 0.0f, 0.024f, t );
			float lensHotspot = exp( -t * 18.0f ) * smoothstep( 0.0f, 0.010f, t );
			float skyTaper    = pow( saturate( 1.0f - t ), 2.05f ) * smoothstep( 0.96f, 0.54f, t );

			// Subtle drifting atmospheric haze / smoke wisps
			float wisp1 = sin( t * 18.0f - vGlobalTime * 0.80f + vPos.x * 0.35f + vPos.z * 0.27f );
			float wisp2 = sin( t * 31.0f + vGlobalTime * 0.48f - vPos.x * 0.21f + uv.x * 6.2831853f );
			float atmoScatter = 0.91f + 0.09f * ( 0.6f * wisp1 + 0.4f * wisp2 );

			// Carbon-arc warm white at mirror -> cool moonlit silver-blue aloft
			float3 arcNearColor = float3( 1.00f, 0.97f, 0.88f );
			float3 skyFarColor  = float3( 0.76f, 0.88f, 1.00f );
			float3 coreColor    = float3( 1.00f, 0.99f, 0.95f );

			float3 shaftColor = lerp( arcNearColor, skyFarColor, smoothstep( 0.04f, 0.60f, t ) );
			float3 vColor = lerp( shaftColor, coreColor, saturate( innerCore * 0.75f + lensHotspot * 0.65f ) );

			float radialProfile = outerSheath * 0.40f + midBeam * 0.36f + innerCore * 0.34f;
			float beamIntensity = ( lensEntry * skyTaper * radialProfile + lensHotspot * pow( NdotV, 1.40f ) * 0.50f ) * atmoScatter;

			float FogColorFactor = 0.0f;
			float FogAlphaFactor = 0.0f;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0f, FOWNoise, FOWHeight, IntelMap );
			float fowAtten = 1.0f - 0.65f * min( FogAlphaFactor, NegFogMultiplier );

			float finalAlpha = saturate( beamIntensity * 0.26f * fowAtten * fBeamPower );
			return float4( vColor, finalAlpha );
		}
	]]

	MainCode PixelPdxMeshAuroraVeil
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float rawRibbonId = In.vUV1.y;
			float winterOnly = ( rawRibbonId < 3.5f ) ? 1.0f : 0.0f;
			float ribbonId = ( rawRibbonId > 3.5f ) ? ( rawRibbonId - 4.0f ) : rawRibbonId;

			// Tight winter-only window (Dec-Feb, melts out in early March) via Central/Northern lowland SnowMudData
			float winterMask = 1.0f;
			if ( winterOnly > 0.5f )
			{
				float zFade = vFoWOpacity_FoWTime_SnowMudFade_MaxGameSpeed.z;
				float2 bg1 = SampleSnowBGLod0( float2( 1925.0f, 1624.0f ), SnowMudData );
				float2 bg2 = SampleSnowBGLod0( float2( 2193.0f, 1642.0f ), SnowMudData );
				float2 bg3 = SampleSnowBGLod0( float2( 2418.0f, 1581.0f ), SnowMudData );
				float2 bg4 = SampleSnowBGLod0( float2( 1700.0f, 1912.0f ), SnowMudData );
				float winterSnow = 0.25f * ( lerp( bg1.x, bg1.y, zFade ) + lerp( bg2.x, bg2.y, zFade ) + lerp( bg3.x, bg3.y, zFade ) + lerp( bg4.x, bg4.y, zFade ) );
				winterMask = smoothstep( 0.22f, 0.36f, winterSnow );
				clip( winterMask - 0.003f );
			}

			float u = saturate( ( frac( In.vUV0.x ) - 0.002f ) / 0.996f );
			float h = saturate( In.vUV0.y );
			float wArc = In.vUV1.x;
			float t = vGlobalTime;

			// Exact complementary cross-fade over overlap zone (0..0.24 and 0.76..1.0) so belt spans stitch seamlessly
			float uFade = smoothstep( 0.0f, 0.24f, u ) * smoothstep( 1.0f, 0.76f, u );

			float baseUndulate = 0.060f + 0.036f * sin( wArc * 2.6f - t * 1.15f ) + 0.020f * cos( wArc * 5.4f + t * 0.85f );
			float hEff = saturate( ( h - baseUndulate ) / ( 1.0f - baseUndulate ) );

			float botEdge = smoothstep( 0.0f, 0.22f, hEff ) * smoothstep( 0.0f, 0.05f, h );
			float topEdge = pow( max( 1.0f - hEff, 0.0001f ), 0.92f ) * smoothstep( 1.0f, 0.72f, hEff ) * smoothstep( 1.0f, 0.94f, h );

			// Visibly gliding world-space vertical curtain drapes & organic substorm waves
			float rArc = wArc + hEff * 0.18f;
			float rBroad = 0.5f + 0.5f * sin( rArc * 4.2f - t * 1.35f );
			float rMid   = 0.5f + 0.5f * sin( rArc * 9.5f + t * 1.80f - hEff * 1.1f );
			float rFine  = 0.5f + 0.5f * sin( rArc * 18.0f - t * 2.25f );
			float rayPattern = 0.42f + 0.28f * rBroad + 0.20f * rMid + 0.10f * rFine;
			float substorm = 0.40f + 0.60f * ( 0.5f + 0.5f * sin( wArc * 1.55f - t * 1.10f + 0.85f * sin( wArc * 0.55f + t * 0.42f ) ) );

			float3 colPink    = float3( 0.96f, 0.28f, 0.64f );
			float3 colEmerald = float3( 0.08f, 0.98f, 0.54f );
			float3 colCyan    = float3( 0.06f, 0.85f, 0.98f );
			float3 colIndigo  = float3( 0.26f, 0.36f, 0.98f );
			float3 colViolet  = float3( 0.66f, 0.22f, 0.98f );
			float3 colMagenta = float3( 0.88f, 0.24f, 0.82f );

			float3 vColor = lerp( colEmerald, colCyan, smoothstep( 0.22f, 0.58f, hEff ) );
			vColor = lerp( vColor, colViolet, smoothstep( 0.50f, 0.84f, hEff ) );
			vColor = lerp( vColor, colMagenta, smoothstep( 0.74f, 0.98f, hEff ) * ( 0.45f + 0.55f * rBroad ) );

			if ( ribbonId > 0.5f && ribbonId < 1.5f )
			{
				vColor = lerp( vColor, float3( 0.12f, 1.00f, 0.68f ), 0.30f * ( 1.0f - hEff ) );
			}
			else if ( ribbonId > 1.5f && ribbonId < 2.5f )
			{
				vColor = lerp( colCyan, colIndigo, smoothstep( 0.16f, 0.50f, hEff ) );
				vColor = lerp( vColor, colViolet, smoothstep( 0.42f, 0.78f, hEff ) );
				vColor = lerp( vColor, colMagenta, smoothstep( 0.70f, 0.98f, hEff ) );
			}
			else if ( ribbonId > 2.5f )
			{
				vColor = lerp( colEmerald, colCyan, smoothstep( 0.20f, 0.65f, hEff ) );
				vColor = lerp( vColor, colViolet, smoothstep( 0.60f, 0.95f, hEff ) );
				rayPattern = 0.68f + 0.32f * rBroad;
			}

			float pinkBand = smoothstep( 0.03f, 0.12f, hEff ) * smoothstep( 0.26f, 0.12f, hEff ) * smoothstep( 0.62f, 0.94f, substorm * rBroad );
			if ( ribbonId < 1.5f )
			{
				vColor = lerp( vColor, colPink, pinkBand * 0.45f );
			}

			float3 vPos = In.vPos_Height.xyz;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );
			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );
			float NdotV = saturate( abs( dot( vInNormal, vToCamDir ) ) );
			float foldDepth = ( ribbonId > 2.5f ) ? lerp( 0.74f, 1.06f, NdotV ) : lerp( 1.16f, 0.84f, pow( max( NdotV, 0.0001f ), 0.75f ) );

			float zoomFade = 1.0f - 0.82f * smoothstep( 1100.0f, 2600.0f, vCamPos.y );
			float FogColorFactor = 0.0f;
			float FogAlphaFactor = 0.0f;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0f, FOWNoise, FOWHeight, IntelMap );
			float fowAtten = 1.0f - 0.08f * min( FogAlphaFactor, NegFogMultiplier );

			// Delicate gossamer transparency so map terrain, borders, and ocean remain crisp underneath
			float ribbonAlphaScale = ( ribbonId > 2.5f ) ? 0.13f : ( ( ribbonId > 1.5f ) ? 0.19f : 0.25f );
			float finalAlpha = saturate( uFade * botEdge * topEdge * rayPattern * substorm * foldDepth * ribbonAlphaScale * zoomFade * fowAtten * winterMask );
			clip( finalAlpha - 0.003f );

			return float4( vColor, finalAlpha );
		}
	]]

	MainCode PixelPdxMeshAuroraRays
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			float rawRibbonId = In.vUV1.y;
			float winterOnly = ( rawRibbonId < 3.5f ) ? 1.0f : 0.0f;
			float ribbonId = ( rawRibbonId > 3.5f ) ? ( rawRibbonId - 4.0f ) : rawRibbonId;

			float winterMask = 1.0f;
			if ( winterOnly > 0.5f )
			{
				float zFade = vFoWOpacity_FoWTime_SnowMudFade_MaxGameSpeed.z;
				float2 bg1 = SampleSnowBGLod0( float2( 1925.0f, 1624.0f ), SnowMudData );
				float2 bg2 = SampleSnowBGLod0( float2( 2193.0f, 1642.0f ), SnowMudData );
				float2 bg3 = SampleSnowBGLod0( float2( 2418.0f, 1581.0f ), SnowMudData );
				float2 bg4 = SampleSnowBGLod0( float2( 1700.0f, 1912.0f ), SnowMudData );
				float winterSnow = 0.25f * ( lerp( bg1.x, bg1.y, zFade ) + lerp( bg2.x, bg2.y, zFade ) + lerp( bg3.x, bg3.y, zFade ) + lerp( bg4.x, bg4.y, zFade ) );
				winterMask = smoothstep( 0.22f, 0.36f, winterSnow );
				clip( winterMask - 0.003f );
			}

			float u = saturate( ( frac( In.vUV0.x ) - 0.002f ) / 0.996f );
			float h = saturate( In.vUV0.y );
			float wArc = In.vUV1.x;
			float t = vGlobalTime;

			float uFade = smoothstep( 0.0f, 0.24f, u ) * smoothstep( 1.0f, 0.76f, u );

			float baseUndulate = 0.060f + 0.036f * sin( wArc * 2.6f - t * 1.15f ) + 0.020f * cos( wArc * 5.4f + t * 0.85f );
			float hEff = saturate( ( h - baseUndulate ) / ( 1.0f - baseUndulate ) );

			float rimDelta = ( hEff - 0.18f ) / 0.25f;
			float lowerGlow = exp( -( rimDelta * rimDelta ) ) * smoothstep( 0.0f, 0.14f, hEff ) * smoothstep( 0.0f, 0.05f, h );
			float upperRays = smoothstep( 0.05f, 0.22f, hEff ) * pow( max( 1.0f - hEff, 0.0001f ), 0.84f ) * smoothstep( 1.0f, 0.66f, hEff ) * smoothstep( 1.0f, 0.94f, h );

			// Visibly dancing vertical light pillars gliding along the northern arc
			float rArc = wArc + hEff * 0.18f;
			float r1 = pow( max( 0.5f + 0.5f * sin( rArc * 10.5f - t * 1.75f ), 0.0001f ), 2.0f );
			float r2 = pow( max( 0.5f + 0.5f * sin( rArc * 20.0f + t * 2.25f - hEff * 1.0f ), 0.0001f ), 2.2f );
			float r3 = pow( max( 0.5f + 0.5f * cos( rArc * 5.4f - t * 1.15f ), 0.0001f ), 1.6f );
			float substorm = 0.36f + 0.64f * ( 0.5f + 0.5f * sin( wArc * 1.55f - t * 1.10f + 0.85f * sin( wArc * 0.55f + t * 0.42f ) ) );

			float pillarGlow = upperRays * ( 0.40f * r3 + 0.44f * r1 + 0.28f * r2 ) + lowerGlow * ( 0.34f + 0.26f * r3 );

			float3 colRimCore = float3( 0.28f, 1.00f, 0.64f );
			float3 colCyanRay = float3( 0.14f, 0.92f, 1.00f );
			float3 colVioRay  = float3( 0.74f, 0.32f, 1.00f );
			float3 colPinkRim = float3( 0.98f, 0.34f, 0.70f );

			float3 vColor = lerp( colRimCore, colCyanRay, smoothstep( 0.20f, 0.56f, hEff ) );
			vColor = lerp( vColor, colVioRay, smoothstep( 0.50f, 0.88f, hEff ) );

			if ( ribbonId > 1.5f )
			{
				vColor = lerp( colCyanRay, colVioRay, smoothstep( 0.18f, 0.74f, hEff ) );
			}
			else
			{
				float pinkCrest = lowerGlow * smoothstep( 0.66f, 0.96f, substorm * r3 );
				vColor = lerp( vColor, colPinkRim, pinkCrest * 0.40f );
			}

			float3 vPos = In.vPos_Height.xyz;
			float3 vInNormal = SafeNormalize( In.vNormal, float3( 0.0f, 1.0f, 0.0f ) );
			float3 vToCamDir = SafeNormalize( vCamPos - vPos, float3( 0.0f, 1.0f, 0.0f ) );
			float NdotV = saturate( abs( dot( vInNormal, vToCamDir ) ) );
			float foldBoost = lerp( 1.18f, 0.84f, pow( max( NdotV, 0.0001f ), 0.72f ) );

			float zoomFade = 1.0f - 0.82f * smoothstep( 1100.0f, 2600.0f, vCamPos.y );
			float FogColorFactor = 0.0f;
			float FogAlphaFactor = 0.0f;
			GetFogFactors( FogColorFactor, FogAlphaFactor, vPos, 0.0f, FOWNoise, FOWHeight, IntelMap );
			float fowAtten = 1.0f - 0.10f * min( FogAlphaFactor, NegFogMultiplier );

			// Translucent ethereal additive glow
			float ribbonStrength = ( ribbonId > 1.5f ) ? 0.17f : 0.22f;
			float finalAlpha = saturate( uFade * pillarGlow * substorm * foldBoost * ribbonStrength * zoomFade * fowAtten * winterMask );
			clip( finalAlpha - 0.003f );

			return float4( vColor, finalAlpha );
		}
	]]

	MainCode PixelPdxMeshInvisible
	[[
		float4 main( VS_OUTPUT_PDXMESHSTANDARD In ) : PDX_COLOR
		{
			clip( -1.0f );
			return float4( 0.0f, 0.0f, 0.0f, 0.0f );
		}
	]]

	MainCode PixelPdxMeshStandardShadow
	[[
			
		float4 main( VS_OUTPUT_PDXMESHSHADOW In ) : PDX_COLOR
		{
			float safeDepthY = ( abs( In.vDepthUV0.y ) > 1e-6f ) ? In.vDepthUV0.y : 1e-6f;
			return float4( In.vDepthUV0.xxx / safeDepthY, 1.0f );
		}
	]]

	MainCode PixelPdxMeshNoShadow
	[[
			
		float4 main( VS_OUTPUT_PDXMESHSHADOW In ) : PDX_COLOR
		{
			clip( -1.f );
			return float4( 1,1,1,1 );
		}
	]]

	MainCode PixelPdxMeshAlphaBlendShadow
	[[
			
		float4 main( VS_OUTPUT_PDXMESHSHADOW In ) : PDX_COLOR
		{
			float4 vColor = tex2D( DiffuseMap, In.vDepthUV0.zw );
			clip( vColor.a - 0.5f );
			float safeDepthY = ( abs( In.vDepthUV0.y ) > 1e-6f ) ? In.vDepthUV0.y : 1e-6f;
			return float4( In.vDepthUV0.xxx / safeDepthY, 1.0f );
		}
	]]

	MainCode PixelDebugNormal
	[[
			
		float4 main( VS_OUTPUT_DEBUGNORMAL In ) : PDX_COLOR
		{
			float4 vColor = float4( 1.0f - In.vOffset, In.vOffset, 0.0f,  1.0f );
			return vColor;
		}
	]]
}


BlendState BlendState
{
	BlendEnable = no
	AlphaTest = no
}

BlendState BlendStateAlphaTest
{
	BlendEnable = no
	AlphaTest = yes
}

BlendState BlendStateAlphaTestTrain
{
	BlendEnable = yes
	SourceBlend = "SRC_ALPHA"
	DestBlend = "INV_SRC_ALPHA"
	WriteMask = "RED|GREEN|BLUE"
}

DepthStencilState DepthStencilStateDisableTransparencyPassthrough
{
	DepthEnable = yes
	StencilEnable = yes
	FrontStencilFailOp = "stencil_op_keep"
	FrontStencilDepthFailOp = "stencil_op_keep"
	FrontStencilPassOp = "stencil_op_replace"
	FrontStencilFunc = "comparison_always"
	StencilRef = 4
	StencilWriteMask = 4
}

DepthStencilState DepthStencilStateTransparencyPassthrough
{
	DepthEnable = yes
	StencilEnable = yes
	FrontStencilFailOp = "stencil_op_keep"
	FrontStencilDepthFailOp = "stencil_op_keep"
	FrontStencilPassOp = "stencil_op_replace"
	FrontStencilFunc = "comparison_always"
	StencilRef = 8
	StencilWriteMask = 8
}

BlendState BlendStateTornado
{
	BlendEnable = yes
	AlphaTest = no
	SourceBlend = "SRC_ALPHA"
	DestBlend = "INV_SRC_ALPHA"
	WriteMask = "RED|GREEN|BLUE"
}

BlendState BlendStateSearchBeam
{
	BlendEnable = yes
	AlphaTest = no
	SourceBlend = "SRC_ALPHA"
	DestBlend = "ONE"
	WriteMask = "RED|GREEN|BLUE"
}

DepthStencilState DepthStencilStateTornado
{
	DepthEnable = yes
	DepthWriteMask = "depth_write_zero"
	DepthFunction = "comparison_less_equal"
	StencilEnable = no
}

Effect PdxMeshStandard
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
}

Effect PdxMeshStandardSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
}

Effect PdxMeshStandardShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshStandardSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}


Effect PdxMeshStandardSnow
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshStandardSnowShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshStandardSnowSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshStandardSnowSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}


Effect PdxMeshAdvanced
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" }
}

Effect PdxMeshAdvancedSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "ATLAS" "RIM_LIGHT"  }
}

Effect PdxMeshAdvancedShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshAdvancedSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}


Effect PdxMeshAdvancedSnow
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateTransparencyPassthrough"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" "PDX_SNOW" }
}

Effect PdxMeshAdvancedSnowSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "ATLAS" "PDX_SNOW" "RIM_LIGHT"  }
}

Effect PdxMeshAdvancedSnowShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshAdvancedSnowSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}


Effect PdxMeshAdvancedSkinnedAlphaTest
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "ALPHA_TEST" "ADD_COLOR" "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshAdvancedSkinnedAlphaTestShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
	Defines = { "ALPHA_TEST" }
}


Effect PdxMeshAdvancedAnimSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "UV_ANIM" "RIM_LIGHT" }
}

Effect PdxMeshAdvancedAnimSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}


Effect PdxMeshAlphaBlend
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	BlendState = "BlendStateAlphaTest"
}

Effect PdxMeshAlphaBlendSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	BlendState = "BlendStateAlphaTest"
}

Effect PdxMeshAlphaBlendShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshAlphaBlendShadow"
}

Effect PdxMeshAlphaBlendSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshAlphaBlendShadow"
}


Effect PdxMeshSnow
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "PDX_SNOW" "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" }
}

Effect PdxMeshSnowSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshSnowShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshSnowSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}


Effect PdxMeshBorder
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshBorder"
	Defines = { "ALPHA_TEST" }
}

Effect PdxMeshBorderShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}


Effect DebugNormal
{
	VertexShader = "VertexDebugNormal"
	PixelShader = "PixelDebugNormal"
}

Effect DebugNormalSkinned
{
	VertexShader = "VertexDebugNormalSkinned"
	PixelShader = "PixelDebugNormal"
}

Effect PdxMeshStandard_NoFoW_NoTISkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
}

Effect PdxMeshStandard_NoFoW_NoTISkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshTrain
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	BlendState = "BlendStateAlphaTestTrain"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" "TRAIN" "ALPHA_TEST" }
}

Effect PdxMeshTrainShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
	Defines = { "TRAIN" }
}

Effect PdxMeshTrainSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	BlendState = "BlendStateAlphaTestTrain"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" "TRAIN" }
}

Effect PdxMeshTrainSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
	Defines = { "TRAIN" }
}

Effect PdxMeshBuilding
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshBuilding"
	DepthStencilState = "DepthStencilStateTransparencyPassthrough"
}

Effect PdxMeshBuildingShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshGlow
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "PDX_SNOW" "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" }
}

Effect PdxMeshGlowShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshGlowLamp
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshGlowLampShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshCityGlowSnwA
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "EMISSIVE" "PDX_SNOW" "PDX_IMPROVED_BLINN_PHONG" "CITY_ANTI_FLICKER" }
}

Effect PdxMeshCityGlowSnwAShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect MioMeshSnow
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "PDX_SNOW" "EMISSIVE" "PDX_IMPROVED_BLINN_PHONG" "RIM_LIGHT" "MIO_LIGHT_SNOW" }
}

Effect MioMeshSnowShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect MioMeshSnowSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshStandard"
	Defines = { "PDX_SNOW" "MIO_LIGHT_SNOW" }
}

Effect MioMeshSnowSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshSearchBase
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
}

Effect PdxMeshSearchBaseShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshSearchHead
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshStandard"
}

Effect PdxMeshSearchHeadShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshStandardShadow"
}

Effect PdxMeshSearchBeam
{
	VertexShader = "VertexPdxMeshSearchBeam"
	PixelShader = "PixelPdxMeshSearchBeam"
	BlendState = "BlendStateSearchBeam"
	DepthStencilState = "DepthStencilStateTornado"
}

Effect PdxMeshSearchBeamShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshSearchBeamSkinned
{
	VertexShader = "VertexPdxMeshSearchBeamSkinned"
	PixelShader = "PixelPdxMeshSearchBeam"
	BlendState = "BlendStateSearchBeam"
	DepthStencilState = "DepthStencilStateTornado"
}

Effect PdxMeshSearchBeamSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshInvisible
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshInvisible"
}

Effect PdxMeshInvisibleShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshTornadoCore
{
	VertexShader = "VertexPdxMeshTornado"
	PixelShader = "PixelPdxMeshTornadoCore"
	BlendState = "BlendStateTornado"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshTornadoCoreSkinned
{
	VertexShader = "VertexPdxMeshTornadoSkinned"
	PixelShader = "PixelPdxMeshTornadoCore"
	BlendState = "BlendStateTornado"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshTornadoCoreShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshTornadoCoreSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshTornado
{
	VertexShader = "VertexPdxMeshTornado"
	PixelShader = "PixelPdxMeshTornado"
	BlendState = "BlendStateTornado"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshTornadoSkinned
{
	VertexShader = "VertexPdxMeshTornadoSkinned"
	PixelShader = "PixelPdxMeshTornado"
	BlendState = "BlendStateTornado"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshTornadoShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshTornadoSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshTumbleweed
{
	VertexShader = "VertexPdxMeshStandard"
	PixelShader = "PixelPdxMeshTumbleweed"
	BlendState = "BlendState"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshTumbleweedSkinned
{
	VertexShader = "VertexPdxMeshStandardSkinned"
	PixelShader = "PixelPdxMeshTumbleweed"
	BlendState = "BlendState"
	DepthStencilState = "DepthStencilStateDisableTransparencyPassthrough"
	Defines = { "PDX_IMPROVED_BLINN_PHONG" }
}

Effect PdxMeshTumbleweedShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshAlphaBlendShadow"
}

Effect PdxMeshTumbleweedSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshAlphaBlendShadow"
}

Effect PdxMeshAuroraVeil
{
	VertexShader = "VertexPdxMeshAurora"
	PixelShader = "PixelPdxMeshAuroraVeil"
	BlendState = "BlendStateTornado"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshAuroraVeilSkinned
{
	VertexShader = "VertexPdxMeshAuroraSkinned"
	PixelShader = "PixelPdxMeshAuroraVeil"
	BlendState = "BlendStateTornado"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshAuroraVeilShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshAuroraVeilSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshAuroraRays
{
	VertexShader = "VertexPdxMeshAurora"
	PixelShader = "PixelPdxMeshAuroraRays"
	BlendState = "BlendStateSearchBeam"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshAuroraRaysSkinned
{
	VertexShader = "VertexPdxMeshAuroraSkinned"
	PixelShader = "PixelPdxMeshAuroraRays"
	BlendState = "BlendStateSearchBeam"
	DepthStencilState = "DepthStencilStateTornado"
	Defines = { "PDX_SNOW" }
}

Effect PdxMeshAuroraRaysShadow
{
	VertexShader = "VertexPdxMeshStandardShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}

Effect PdxMeshAuroraRaysSkinnedShadow
{
	VertexShader = "VertexPdxMeshStandardSkinnedShadow"
	PixelShader = "PixelPdxMeshNoShadow"
}
